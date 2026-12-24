"""Exterior features of generation 3: the pieces that make a building read as what it is and where it is from.

Each feature is a function feature(eng) that adds blocks to the blueprint of a StructureEngine.  They only ever build
where nothing is (or replace wall blocks that face the street), within the lot: x in -1..w (the lot's side margins),
z in -2..d (the front yard and the back margin), so neighbouring buildings never overlap.  Nothing a feature builds
stands in a doorway, a window's light is only covered by things meant to (awnings, balconies), and every feature keeps
the path from the street to the front door clear.
"""
from ...world import blocks as B
from ..blueprint import PH_FURNISH, PH_OPEN, PH_ROOF, PH_WALL

N_, E_, S_, W_ = 0, 1, 2, 3
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
b = B.bid


# ------------------------------------------------------------------------------------------------ helpers
def free(eng, x, y, z):
    return eng.bp.get(x, y, z) in (None, 0)


def solid_wall(eng, x, y, z):
    v = eng.bp.get(x, y, z)
    return bool(v) and B.SHAPE[v] == "cube" and B.OPAQUE[v]


def front_wall_xs(eng, y):
    """x of the front wall at z = 0 that is solid at height y (not the door, not a window)."""
    return [x for x in range(eng.w) if solid_wall(eng, x, y, 0)]


def in_lot(eng, x, z):
    return -1 <= x <= eng.w and -2 <= z <= eng.d


def front_width(eng):
    """The front wall's extent at z = 0 around the door: (x0, x1)."""
    xs = [x for x in range(eng.w) if (x, 0) in eng.allcells]
    dx = eng.door_x
    lo = hi = dx
    while lo - 1 in xs:
        lo -= 1
    while hi + 1 in xs:
        hi += 1
    return lo, hi


def core_top(eng):
    return eng.wings[0].top(eng.base)


def front_wing(eng):
    for wg in eng.wings:
        if (eng.door_x, 0) in wg.cells and wg.lift == 0:
            return wg
    return eng.wings[0]


# ------------------------------------------------------------------------------------------------ door, signs, lights
def sign(eng):
    bp = eng.bp
    y = eng.base + 1
    text = eng.spec.get("name") or eng.spec.get("store") or eng.arch.label_for(eng.cult, eng.tech)
    for sx in (eng.door_x + 1, eng.door_x - 1):
        if 0 <= sx < eng.w and solid_wall(eng, sx, y + 2, 0) and free(eng, sx, y + 2, -1):
            bp.set(sx, y + 2, -1, b("sign"), N_)
            bp.tile(sx, y + 2, -1, {"type": "sign", "text": text})
            bp.anchor("sign", sx, y + 2, -1, text=text)
            return True
    return False


def lamps(eng):
    bp = eng.bp
    y = eng.base + 1
    lo = eng.p.get("light_out")
    if lo not in (b("torch"), b("lantern")):
        lo = b("lantern")
    for dx in (-2, 2) if eng.arch.public else (-1, 1):
        x = eng.door_x + dx
        if 0 < x < eng.w - 1 and solid_wall(eng, x, y + 1, 0) and free(eng, x, y + 1, -1) and free(eng, x, y, -1):
            bp.set(x, y + 1, -1, lo, N_)


def awning(eng):
    bp = eng.bp
    y = eng.base + 3
    cols = [B.AWNING[c] for c in ("red", "green", "blue", "yellow")]
    aw = eng.p.get("awning") if eng.cult == "neo" else cols[(eng.spec.get("variant", 0) + eng.tier) % len(cols)]
    lo, hi = front_width(eng)
    for x in range(max(lo, eng.door_x - 3), min(hi, eng.door_x + 3) + 1):
        if free(eng, x, y, -1) and bp.get(x, y, 0) not in (None, 0) and free(eng, x, y - 1, -1) and free(eng, x, y - 2, -1):
            bp.set(x, y, -1, aw)


def flower_boxes(eng):
    bp = eng.bp
    win = eng.p.get("window")
    for wg in eng.wings:
        for k in range(wg.lift, wg.lift + wg.floors):
            y0 = eng.slab_y(wg, k)
            for x in range(wg.x0, wg.x1 + 1):
                if (x, 0) not in wg.cells or abs(x - eng.door_x) <= 1:
                    continue
                v = bp.get(x, y0 + 2, 0)
                if not v or v == 0 or B.OPAQUE[v]:
                    continue
                if free(eng, x, y0 + 1, -1) and (k > 0 or free(eng, x, y0 + 2, -1)):
                    bp.set(x, y0 + 1, -1, b("flower_box"), N_)


def porch(eng):
    """A covered porch before the door: a plank floor, two posts and a little roof."""
    bp = eng.bp
    dx = eng.door_x
    lo, hi = front_width(eng)
    x0, x1 = max(lo, dx - 2), min(hi, dx + 2)
    if x1 - x0 < 4:
        return
    floor = eng.p["floor"] if eng.p["floor"] not in (b("dirt"), b("sand"), b("gravel")) else B.PLANKS["oak"]
    post = eng.p.get("corner") if eng.p.get("corner") in B.LOG.values() else eng.p.get("fence") or B.FENCE["oak"]
    if B.SHAPE[post] not in ("fence", "cube", "wall"):
        post = B.FENCE["oak"]
    roof = eng.p["roof_st"]
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            if not free(eng, x, 1, z) or not free(eng, x, 2, z):
                return
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            bp.set(x, 0, z, floor)
    for x in (x0, x1):
        for y in (1, 2, 3):
            bp.set(x, y, -2, post)
    for x in range(x0, x1 + 1):
        if free(eng, x, 4, -1):
            bp.set(x, 4, -1, eng.p["roof"])
        if free(eng, x, 4, -2):
            bp.set(x, 4, -2, roof, S_)


def portico(eng):
    """A classical portico: columns before the door carrying an entablature and a pediment (a giant order on halls)."""
    bp = eng.bp
    dx = eng.door_x
    lo, hi = front_width(eng)
    half = 3 if (hi - lo) >= 8 else 2
    x0, x1 = max(lo, dx - half), min(hi, dx + half)
    if x1 - x0 < 4:
        return
    wg = front_wing(eng)
    h = min(wg.top(eng.base), 4 * min(2, wg.floors) if wg.h == 3 else wg.top(eng.base))
    col = b("column_marble") if eng.cult in ("aurelian", "elder", "sun") or eng.tier >= 3 else b("limestone_bricks")
    trim = eng.p.get("trim") or b("limestone_bricks")
    if B.SHAPE[trim] != "cube":
        trim = b("limestone_bricks")
    st = B.STAIRS["limestone"] if eng.cult not in ("aurelian", "elder") else B.STAIRS["marble"]
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            for y in range(1, h):
                if not free(eng, x, y, z):
                    return
    floor = b("marble_tiles") if eng.tier >= 3 else b("limestone_bricks")
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            bp.set(x, 0, z, floor)
    cols = [x for x in range(x0, x1 + 1, 2) if x != dx] + ([x1] if (x1 - x0) % 2 else [])
    for x in sorted(set(cols)):
        if x == dx:
            continue
        for y in range(1, h):
            bp.set(x, y, -2, col)
    for x in range(x0, x1 + 1):
        for z in (-1, -2):
            bp.set(x, h, z, trim)
    # the pediment: a low gable across the front
    lvl = 0
    while x0 + lvl <= x1 - lvl:
        y = h + 1 + lvl
        for x in range(x0 + lvl, x1 - lvl + 1):
            for z in (-1, -2):
                if not free(eng, x, y, z):
                    continue
                if x == x0 + lvl and x0 + lvl < x1 - lvl:
                    bp.set(x, y, z, st, E_)
                elif x == x1 - lvl and x0 + lvl < x1 - lvl:
                    bp.set(x, y, z, st, W_)
                else:
                    bp.set(x, y, z, trim)
        lvl += 1
        if lvl > 3:
            break


def colonnade(eng):
    """A stoa: a row of columns along the front under a flat roof - a covered walk before shops and halls."""
    bp = eng.bp
    lo, hi = front_width(eng)
    col = b("column_marble") if eng.cult in ("aurelian", "elder") else (b("sandstone_bricks") if eng.cult == "sun" else eng.p.get("corner") or b("stone_bricks"))
    if B.SHAPE[col] != "cube":
        col = b("stone_bricks")
    roof = B.SLAB["sandstone"] if eng.cult == "sun" else (B.SLAB["marble"] if eng.cult in ("aurelian", "elder") else B.SLAB["stone"])
    for x in range(lo, hi + 1):
        if not (free(eng, x, 1, -1) and free(eng, x, 2, -1) and free(eng, x, 3, -1)):
            return
    for x in range(lo, hi + 1):
        if (x - lo) % 2 == 0 and x != eng.door_x and abs(x - eng.door_x) != 0:
            for y in (1, 2, 3):
                bp.set(x, y, -1, col)
        if free(eng, x, 4, -1):
            bp.set(x, 4, -1, roof, 1)


def balconies(eng):
    """Balconies under some upper windows of the street front, with a railing in the culture's metal or wood."""
    bp = eng.bp
    rail = eng.style.rail_block(eng)
    slab = eng.style.slab_block(eng)
    for wg in eng.wings:
        if wg.z0 != 0 or wg.floors < 2:
            continue
        for k in range(wg.lift + 1, wg.lift + wg.floors):
            y0 = eng.slab_y(wg, k)
            for x in range(wg.x0 + 1, wg.x1):
                v = bp.get(x, y0 + 2, 0)
                if not v or B.OPAQUE[v] or (x - wg.x0) % 4 != 2:
                    continue
                cells = [(xx, -1) for xx in (x - 1, x, x + 1)]
                if not all(free(eng, cx, y0, cz) and free(eng, cx, y0 + 1, cz) and (cx, 0) in wg.cells for (cx, cz) in cells):
                    continue
                for (cx, cz) in cells:
                    bp.set(cx, y0, cz, slab)
                    bp.set(cx, y0 + 1, cz, rail)


def chimney(eng):
    p = eng.p
    if not p.get("chimney") or p.get("stove") not in (b("fireplace"), b("stove")):
        return
    core = eng.wings[0]
    if not core.is_rect() or core.width < 5:
        return
    top = core.top(eng.base)
    for (cx, cz) in ((core.x1 - 1, core.z1 - 1), (core.x0 + 1, core.z1 - 1), (core.x1 - 1, core.z0 + 1)):
        if (cx, cz) in eng.taller_cells(top):
            continue
        roof = top
        for y in range(top + 1, top + 24):
            if not free(eng, cx, y, cz):
                roof = y
        h = max(roof + 2, top + 3)
        mat = b("bricks") if eng.tier >= 2 else b("cobblestone")
        if eng.cult in ("stone",):
            mat = b("stone_bricks")
        eng.bp.phase = PH_ROOF
        for y in range(top + 1, h):
            eng.bp.set(cx, y, cz, mat)
        eng.bp.set(cx, h, cz, b("chimney_top"))
        return


def smokestack(eng):
    """A factory's smokestack: a tall brick column from its roof, sooty at the top."""
    core = eng.wings[0]
    top = core.top(eng.base)
    cx, cz = core.x1 - 2, core.z1 - 2
    if (cx, cz) not in core.interior():
        return
    eng.bp.phase = PH_ROOF
    h = top + 9 + eng.tier
    for y in range(top + 1, h):
        eng.bp.set(cx, y, cz, b("smokestack") if y < h - 2 else b("dirty_bricks"))
    eng.bp.set(cx, h, cz, b("chimney_top"))


def banners(eng):
    bp = eng.bp
    ban = eng.style.banner_block(eng)
    y = eng.base + 3
    lo, hi = front_width(eng)
    for dx in (-3, 3, -5, 5):
        x = eng.door_x + dx
        if lo < x < hi and solid_wall(eng, x, y, 0) and free(eng, x, y, -1) and free(eng, x, y - 1, -1):
            bp.set(x, y, -1, ban, N_)


def clock(eng):
    """A clock face high on the front (a town hall's, a station's, a guild's), or on the tower when there is one."""
    bp = eng.bp
    tw = [wg for wg in eng.wings if "tower" in wg.tags and wg.z0 == 0]
    if tw:
        wg = tw[0]
        x = (wg.x0 + wg.x1) // 2
        y = wg.top(eng.base) - 2
    else:
        x = eng.door_x
        y = core_top(eng) - 2
    if y > 4 and solid_wall(eng, x, y, 0):
        bp.set(x, y, 0, b("clock_face"))


def bell(eng):
    """A bell hung in the top storey of the tower (or under the core's roof slab over the hall)."""
    tw = [wg for wg in eng.wings if "tower" in wg.tags]
    wg = tw[0] if tw else None
    if wg is None:
        return
    x, z = (wg.x0 + wg.x1) // 2, (wg.z0 + wg.z1) // 2
    y = wg.top(eng.base) - 1
    if free(eng, x, y, z) and eng.bp.get(x, y + 1, z):
        eng.bp.set(x, y, z, b("bell"))
        # open the tower's top storey into a belfry: arches in each face
        for (ax, az) in (((wg.x0 + wg.x1) // 2, wg.z0), ((wg.x0 + wg.x1) // 2, wg.z1), (wg.x0, (wg.z0 + wg.z1) // 2), (wg.x1, (wg.z0 + wg.z1) // 2)):
            for yy in (y - 1, y - 2):
                if solid_wall(eng, ax, yy, az):
                    eng.bp.set(ax, yy, az, b("iron_bars"))


def buttresses(eng):
    """Stepped buttresses along the long side walls of a tall hall."""
    bp = eng.bp
    core = eng.wings[0]
    if core.h < 7 or not core.is_rect():
        return
    mat = eng.p.get("found") or b("stone_bricks")
    st = B.STAIRS["stone"]
    top = core.top(eng.base)
    for z in range(core.z0 + 2, core.z1 - 1, 3):
        for (x, out, face) in ((core.x0, -1, E_), (core.x1, 1, W_)):
            ox = x + out
            if not in_lot(eng, ox, z) or ox < -1 or ox > eng.w:
                continue
            if any(not free(eng, ox, y, z) for y in range(1, top - 1)):
                continue
            if (ox, z) in eng.allcells:
                continue
            for y in range(1, top - 2):
                bp.set(ox, y, z, mat)
            bp.set(ox, top - 2, z, st, face)


def crenellation(eng):
    """Battlements on the flat roofs (keeps, gatehouses, guard towers, the stone peoples' halls)."""
    bp = eng.bp
    groups = {}
    for wg in eng.wings:
        groups.setdefault(wg.top(eng.base), []).append(wg)
    for top, wings in groups.items():
        cells = set()
        for wg in wings:
            cells |= wg.cells
        skip = eng.taller_cells(top)
        mat = eng.p.get("found") or b("stone_bricks")
        for (x, z) in cells:
            if (x, z) in skip:
                continue
            if not any((x + dx, z + dz) not in cells for dx, dz in NEIGH):
                continue
            v = bp.get(x, top + 1, z)
            if v not in (None, 0) and B.SHAPE[v] not in ("cube",):
                continue
            if v in (None, 0):
                bp.set(x, top + 1, z, mat)
            if (x + z) % 2 == 0 and free(eng, x, top + 2, z):
                bp.set(x, top + 2, z, mat)


def rooftop(eng, flats, top, skip):
    """Machinery and life on a flat roof: air handlers, a water tank, solar panels, an antenna, a garden."""
    bp = eng.bp
    cells = set()
    for wg in flats:
        cells |= wg.cells
    inner = [c for c in cells if c not in skip and all((c[0] + dx, c[1] + dz) in cells for dx, dz in NEIGH)
             and free(eng, c[0], top + 1, c[1])]
    if len(inner) < 6:
        return
    inner.sort()
    rng = eng.rng
    bp.phase = PH_ROOF
    tech, cult = eng.tech, eng.cult
    if eng.style.garden_roof(eng) and len(inner) >= 16 and rng.random() < 0.6:
        # a roof garden: a lawn in one sweep, a small tree or two, planters along the edge
        xs = [c[0] for c in inner]
        zs = [c[1] for c in inner]
        cx, cz = (min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0
        rx, rz = max(1.0, (max(xs) - min(xs)) / 2.0), max(1.0, (max(zs) - min(zs)) / 2.0)
        lawn = b("moss_block") if cult in ("verdant", "elder") else b("grass")
        for (x, z) in inner:
            e = ((x - cx) / rx) ** 2 + ((z - cz) / rz) ** 2
            if e < 0.55:
                bp.set(x, top + 1, z, lawn)
            elif e > 0.85 and (x + 2 * z) % 3 == 0:
                bp.set(x, top + 1, z, b("planter"))
        trees = [c for c in inner if ((c[0] - cx) / rx) ** 2 + ((c[1] - cz) / rz) ** 2 < 0.3]
        rng.shuffle(trees)
        leaf = B.LEAVES["blossom"] if cult == "neo" else (B.LEAVES["willow"] if cult == "elder" else B.LEAVES["oak"])
        for (x, z) in trees[:1 if len(inner) < 60 else 2]:
            bp.set(x, top + 2, z, B.LOG["oak"])
            bp.set(x, top + 3, z, B.LOG["oak"])
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if (x + dx, z + dz) in cells and free(eng, x + dx, top + 4, z + dz):
                        bp.set(x + dx, top + 4, z + dz, leaf)
            if free(eng, x, top + 5, z):
                bp.set(x, top + 5, z, leaf)
        return
    picks = rng.sample(inner, min(len(inner), 3 if len(inner) < 30 else 6))
    for i, (x, z) in enumerate(picks):
        if not free(eng, x, top + 1, z):
            continue
        if tech > 0.72 and i % 2 == 0:
            bp.set(x, top + 1, z, b("solar_panel"))
            for dx in (1, -1):
                if (x + dx, z) in inner and free(eng, x + dx, top + 1, z):
                    bp.set(x + dx, top + 1, z, b("solar_panel"))
        elif tech > 0.45:
            bp.set(x, top + 1, z, b("gear_block"))
            if free(eng, x, top + 2, z):
                bp.set(x, top + 2, z, b("metal_grate"))
        else:
            bp.set(x, top + 1, z, b("barrel"))
    if cult in ("iron", "meridian") and 0.35 < tech < 0.85 and len(inner) >= 12:
        x, z = inner[len(inner) // 3]
        if all(free(eng, x + a, top + 1 + yy, z + c) for a in (0, 1) for c in (0, 1) for yy in (0, 1, 2)):
            for a in (0, 1):
                for c in (0, 1):
                    bp.set(x + a, top + 1, z + c, B.FENCE["dark"])
                    bp.set(x + a, top + 2, z + c, b("water_tank"))
                    bp.set(x + a, top + 3, z + c, b("water_tank"))
    if tech > 0.6 and eng.top_all >= 12:
        x, z = inner[-1]
        if free(eng, x, top + 1, z):
            for y in range(top + 1, top + 5):
                bp.set(x, y, z, b("steel_beam"))
            bp.set(x, top + 5, z, b("lamp_block") if tech < 0.85 else b("led_panel"))


def skylights(eng):
    """Glass let into a flat or low roof over a big hall (factories, markets, malls, stations)."""
    core = eng.wings[0]
    top = core.top(eng.base)
    for (x, z) in core.interior():
        if (x - core.x0) % 3 == 1 and (z - core.z0) % 4 == 2:
            v = eng.bp.get(x, top, z)
            if v and B.SHAPE[v] == "cube":
                eng.bp.set(x, top, z, b("glass"))


def neon_blade(eng):
    bp = eng.bp
    if eng.floors < 2:
        return
    neon = [B.NEON[c] for c in ("pink", "cyan", "amber", "red", "blue", "purple", "green") if c in B.NEON]
    col = neon[(eng.spec.get("seed", 0) // 7) % len(neon)]
    lo, hi = front_width(eng)
    for sx in (hi, lo):
        if abs(sx - eng.door_x) > 1:
            for yy in range(eng.base + 3, min(core_top(eng), eng.base + 2 + 3 * eng.floors)):
                if free(eng, sx, yy, -1) and bp.get(sx, yy, 0):
                    bp.set(sx, yy, -1, col)
            return


def paper_lanterns(eng):
    bp = eng.bp
    y = eng.base + 3
    for dx in (-1, 1):
        x = eng.door_x + dx
        if 0 <= x < eng.w and free(eng, x, y, -1) and bp.get(x, y + 1, -1):
            bp.set(x, y, -1, b("paper_lantern"))
        elif 0 <= x < eng.w and free(eng, x, y, -1) and free(eng, x, y - 1, -1) and solid_wall(eng, x, y, 0):
            bp.set(x, y, -1, b("lantern"), N_)


def noren(eng):
    y = eng.base + 3
    if free(eng, eng.door_x, y, -1) and eng.bp.get(eng.door_x, y, 0):
        eng.bp.set(eng.door_x, y, -1, eng.p.get("awning") or B.WOOL["blue"])


def kawara_canopy(eng):
    """A tiled canopy over the ground floor of a two-storey machiya, lanterns under it by the door."""
    if eng.floors < 2:
        return
    bp = eng.bp
    lo, hi = front_width(eng)
    y = eng.base + 4
    for x in range(lo, hi + 1):
        if free(eng, x, y, -1) and bp.get(x, y, 0):
            bp.set(x, y, -1, eng.p["roof_st"], S_)


def rune_lamps(eng):
    bp = eng.bp
    y = eng.base + 1
    for dx in (-1, 1):
        x = eng.door_x + dx
        if 0 < x < eng.w - 1 and solid_wall(eng, x, y + 1, 0):
            bp.set(x, y + 1, 0, b("rune_lamp"))
    for x in range(eng.door_x - 1, eng.door_x + 2):
        if solid_wall(eng, x, y + 2, 0):
            bp.set(x, y + 2, 0, b("ancient_trim"))


def glyph_band(eng):
    """A band of carved glyph stone at the floor levels of an Elder hall."""
    bp = eng.bp
    for wg in eng.wings:
        for k in range(wg.lift + 1, wg.lift + wg.floors + 1):
            y = eng.slab_y(wg, k)
            for c in wg.perimeter():
                if any(eng.outside_at((c[0] + dx, c[1] + dz), y) for dx, dz in NEIGH):
                    v = bp.get(c[0], y, c[1])
                    if v and B.SHAPE[v] == "cube" and B.OPAQUE[v]:
                        bp.set(c[0], y, c[1], b("ancient_glyphs") if (c[0] + c[1]) % 3 else b("ancient_trim"))


def timber(eng):
    """Half-timbering on the upper storeys (plaster panels in an oak frame; crossed braces between the windows)."""
    bp = eng.bp
    for wg in eng.wings:
        for k in range(wg.lift + 1, wg.lift + wg.floors):
            y0 = eng.slab_y(wg, k)
            for c in wg.perimeter():
                if not any(eng.outside_at((c[0] + dx, c[1] + dz), y0 + 2) for dx, dz in NEIGH):
                    continue
                for y in range(y0 + 1, y0 + 4):
                    v = bp.get(c[0], y, c[1])
                    if not v or not B.OPAQUE[v] or B.SHAPE[v] != "cube" or v in B.LOG.values():
                        continue
                    pos = c[0] + c[1]
                    bp.set(c[0], y, c[1], b("timber_cross") if (pos % 3 == 0 and y == y0 + 2) else b("timber_frame"))


def court_garden(eng):
    """The open court of a courtyard building: a fountain in the middle, paths, plants and benches people can reach
    through the court door (the engine cut it before the rooms were laid out)."""
    bp = eng.bp
    court = eng.court_cells
    if not court:
        return
    xs = [c[0] for c in court]
    zs = [c[1] for c in court]
    cx, cz = (min(xs) + max(xs)) // 2, (min(zs) + max(zs)) // 2
    ground = eng.style.court_ground(eng)
    for (x, z) in court:
        bp.set(x, 0, z, ground)
    door = eng.court_door
    if (cx, cz) in court and (cx, cz) != door:
        bp.set(cx, 1, cz, b("fountain") if eng.tier >= 1 else b("well"))
        stand = None
        for dx, dz in NEIGH:
            if (cx + dx, cz + dz) in court:
                stand = (cx + dx, 1, cz + dz)
                break
        bp.anchor("water_source", cx, 1, cz, block=bp.get(cx, 1, cz), stand=stand, open_air=True) if stand else None
    plants = eng.style.court_plants(eng)
    corners = [(min(xs), min(zs)), (max(xs), min(zs)), (min(xs), max(zs)), (max(xs), max(zs))]
    for i, (x, z) in enumerate(corners):
        if (x, z) in court and (x, z) != door and free(eng, x, 1, z):
            bp.set(x, 1, z, plants[i % len(plants)])
    for (x, z) in ((cx - 2, cz), (cx + 2, cz)):
        if (x, z) in court and free(eng, x, 1, z) and (x, z) != door:
            face = E_ if x < cx else W_
            bp.set(x, 1, z, b("bench"), face)
            bp.anchor("seat", x, 1, z, face=face, block=b("bench"), open_air=True, stand=(x + (1 if x < cx else -1), 1, z))


def crown(eng):
    """The top of a tower: a stepped crown in the trim, and a mast or spire that lights the sky at night."""
    bp = eng.bp
    core = eng.wings[0]
    top = core.top(eng.base)
    if core.floors < 5:
        return
    cx, cz = (core.x0 + core.x1) // 2, (core.z0 + core.z1) // 2
    trim = eng.p.get("trim") if eng.p.get("trim") and B.SHAPE[eng.p["trim"]] == "cube" and not B.LIGHT[eng.p["trim"]] else b("white_composite") if eng.tech > 0.8 else b("stone_bricks")
    # a stepped crown: two shrinking rings above the parapet
    for i, y in enumerate((top + 2, top + 3)):
        inset = 2 + i * 2
        x0, x1, z0, z1 = core.x0 + inset, core.x1 - inset, core.z0 + inset, core.z1 - inset
        if x1 - x0 < 2 or z1 - z0 < 2:
            break
        for x in range(x0, x1 + 1):
            for z in (z0, z1):
                if free(eng, x, y, z) and (x, z) in core.cells:
                    bp.set(x, y, z, trim)
        for z in range(z0, z1 + 1):
            for x in (x0, x1):
                if free(eng, x, y, z) and (x, z) in core.cells:
                    bp.set(x, y, z, trim)
    if not free(eng, cx, top + 1, cz):
        return
    h = 6 + min(10, core.floors // 2)
    for y in range(top + 1, top + h):
        bp.set(cx, y, cz, b("steel_beam") if eng.tech > 0.6 else trim)
    bp.set(cx, top + h, cz, b("led_panel") if eng.tech > 0.85 else b("lamp_block"))


FEATURES = {
    "sign": sign, "lamps": lamps, "awning": awning, "flower_boxes": flower_boxes, "porch": porch, "portico": portico,
    "colonnade": colonnade, "balconies": balconies, "chimney": chimney, "smokestack": smokestack, "banners": banners,
    "clock": clock, "bell": bell, "buttresses": buttresses, "crenellation": crenellation, "skylights": skylights,
    "neon_blade": neon_blade, "paper_lanterns": paper_lanterns, "noren": noren, "kawara_canopy": kawara_canopy,
    "rune_lamps": rune_lamps, "glyph_band": glyph_band, "timber": timber, "court_garden": court_garden, "crown": crown,
}
