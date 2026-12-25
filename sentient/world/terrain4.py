"""Chunk generator, generation 4 (docs/generation4.md): the living world of generation 3 on a taller, wilder land, with towns that
lie on it.

The passes are terrain2's; what differs is here: the ground of the high country, banks and shores, the machine blight
(blighted()), and the towns.  A town of generation 4 has no level of its own: its plan (build/city4.py) says how high every street
cell, every step and every lot lies, and towns() brings the land to it - cuts banks and holds them with walls, builds up what falls
away on courses of stone, lays half steps where a street climbs, throws bridges over the water - and then sets every building on its
own lot.  A pure function of (seed, map features, town records, overrides), as before.
"""
import random

from ..core.rng import hash64, hash01
from . import blocks as B, kit as K
from . import flora
from ..build.blueprint import rotate_xz
from . import terrain as T1
from . import terrain2 as T2
from .chunk import Chunk, CS, H
from .lie import lie_of
from . import wild4, wilds4
from .terrain2 import (AIR, ASH, BASALT, BEDROCK, BI, BIOMES, CLAY, COARSE, CRACKED, DEEPSLATE, DIRT, DRY_GRASS, FERN, FLOWER, FREEZING, GRANITE, GRASS, GRASS_TIP, GRAVEL, ICE,
                       LAVA, LEAF_IDS, LIMESTONE, LITTER, MOSS, MUD, OBSIDIAN, OPEN3_PAD, PACKED_ICE, PODZOL, RED_SAND, SAND, SANDSTONE, SCRAP, SEA, SNOW_BLOCK, SNOW_LAYER, SNOWY,
                       STONE, STONE_BRICKS, SURF, TALL_GRASS, TERRA_BANDS, WATER, WATER_B, _cave_life3, _caves, _formations, _open_points3, _ores, _pois, _vegetation3,
                       patch_thr)

b = B.bid
KID = B.KIT_ID
NEIGH = ((0, -1), (1, 0), (0, 1), (-1, 0))
LOGS = set(B.LOG.values())
BLIGHT_HIDE, BLIGHT_SINEW, BLIGHT_BONE, BLIGHT_VEIN = b("blight_hide"), b("blight_sinew"), b("blight_bone"), b("blight_vein")


def laid_near(ctx, xa, za, xb, zb):
    """The cells between these corners that a town has laid - streets, lots, the banks round them - or that something standing alone in the
    country keeps clear (wilds4.py), as a set, or None: no wild tree has its foot there (its trunk would be cleared away, and its
    crown hang in the air beyond)."""
    out = None
    for _gx, _gz, s in wilds4.near(ctx, xa, za, xb, zb):
        r = s[6]
        if s[0] + r < xa or s[0] - r > xb or s[1] + r < za or s[1] - r > zb:
            continue
        out = set() if out is None else out
        for x in range(max(xa, s[0] - r), min(xb, s[0] + r) + 1):
            for z in range(max(za, s[1] - r), min(zb, s[1] + r) + 1):
                if (x - s[0]) ** 2 + (z - s[1]) ** 2 <= r * r:
                    out.add((x, z))
    for t in ctx.towns:
        R = t["r"] * 1.24 + 46
        if t["x"] + R < xa or t["x"] - R > xb or t["z"] + R < za or t["z"] - R > zb:
            continue
        plan, plots = T1.town_plot_list(ctx, t["id"])
        if "sy" not in plan:
            continue
        out = set() if out is None else out
        st, yard = plan["streets"], plan.get("yard") or {}
        for x in range(xa, xb + 1):
            for z in range(za, zb + 1):
                if (x, z) in st or (x, z) in yard:
                    out.add((x, z))
        for pl in plots:
            if pl.get("spec") and not pl.get("demolished"):
                p = pl.get("pad") or [pl["x0"] - 1, pl["z0"] - 1, pl["x1"] + 1, pl["z1"] + 1]
                for x in range(max(xa, p[0]), min(xb, p[2]) + 1):
                    for z in range(max(za, p[1]), min(zb, p[3]) + 1):
                        out.add((x, z))
    return out


class GenContext(T2.GenContext):
    """Per-process generator state for generation-4 worlds."""
    top = H
    g4 = True

    def laid(self, xa, za, xb, zb):
        return laid_near(self, xa, za, xb, zb)

    def alone(self, xa, za, xb, zb):
        """What stands alone in or near the box: [(x, z, radius)]."""
        return [(s[0], s[1], s[6]) for _gx, _gz, s in wilds4.near(self, xa, za, xb, zb, 40)]


def _hold_water(cols):
    """No water stands higher than the dry ground beside it: the bank is raised to it."""
    for (lx, lz), (h, biome, info) in list(cols.items()):
        if (info and info.get("water") is not None) or h < WATER:
            continue
        up = None
        for dx, dz in NEIGH:
            q = cols.get((lx + dx, lz + dz))
            if q is not None and q[2] and q[2].get("water") is not None and q[0] < q[2]["water"] and h < q[2]["water"] and q[2].get("fall") is None:
                up = max(up or 0, int(q[2]["water"]))
        if up is not None and up - h <= 6:
            cols[(lx, lz)] = (up, biome, info)


def _seal_shores(ch, cols, surf_y):
    """No cave opens into the side of a river, a lake or the sea: there the rock between them stands."""
    for lx in range(CS):
        for lz in range(CS):
            lo = hi = None
            for dx, dz in NEIGH:
                q = cols[(lx + dx, lz + dz)]
                w = q[2].get("water") if q[2] else None
                if w is None and q[0] < WATER:
                    w = WATER
                if w is not None and w > q[0]:
                    lo = q[0] + 1 if lo is None else min(lo, q[0] + 1)
                    hi = int(w) if hi is None else max(hi, int(w))
            if lo is not None:
                for y in range(max(2, lo), min(hi, surf_y[lx][lz]) + 1):
                    if ch.get(lx, y, lz) == AIR:
                        ch.set(lx, y, lz, STONE)


def ground(ctx, x, z, h, bname, wl, drop):
    """What the land is made of at a column that stands `drop` above its lowest neighbour: (surface, under it, how deep, whether
    its walls show coloured bands, the rock, and the two patch noises).  The distant land (farview.py) asks the same."""
    seed, P = ctx.seed, ctx.P
    surf, sub, depth = SURF.get(bname, (GRASS, DIRT, 3))
    g = ctx.geo.noise2(x / 96.0, z / 96.0)
    rock = GRANITE if g > 0.45 else (LIMESTONE if g < -0.5 else STONE)
    if bname in ("volcanic", "wasteland") and g > 0.15:
        rock = BASALT
    banded = False
    # surface variety, in patches (two noise fields with a little grain at the edges): never salt-and-pepper
    pa = ctx.n_patch.noise2(x / 11.0, z / 11.0) + (hash01(seed, x, z, "srf") - 0.5) * 0.12
    pb = ctx.n_patch2.noise2(x / 7.0 + 40.0, z / 7.0 - 70.0) + (hash01(seed, x, z, "srf2") - 0.5) * 0.12
    if bname in ("dark_forest", "autumn_forest", "bamboo_forest") and pa > patch_thr(0.3):
        surf = PODZOL
    elif bname == "taiga" and pa > patch_thr(0.45):
        surf = GRASS
    elif bname == "giant_taiga":
        surf = COARSE if pa > patch_thr(0.2) else (MOSS if pb > patch_thr(0.15) else PODZOL)
    elif bname == "savanna":
        surf = DRY_GRASS if pa > patch_thr(0.45) else (COARSE if pb > patch_thr(0.12) else GRASS)
    elif bname == "highlands" and pa > patch_thr(0.15):
        surf = COARSE
    elif bname == "alpine_meadow" and pb > patch_thr(0.08):
        surf = STONE
    elif bname == "swamp" and pa > patch_thr(0.25):
        surf = MUD
    elif bname == "wasteland" and pa > patch_thr(0.4):
        surf = CRACKED
    elif bname == "volcanic":
        surf = ASH if pa > patch_thr(0.35) else (OBSIDIAN if pb > patch_thr(0.06) else BASALT)
    elif bname == "badlands":
        surf = COARSE if pa > patch_thr(0.15) else (DRY_GRASS if pb > patch_thr(0.15) else RED_SAND)
        banded = True
    elif bname == "mountains":
        if h > 112:
            surf = GRAVEL if pb > patch_thr(0.24) else STONE
        elif h < 92 or pa > patch_thr(0.45 - (h - 92) * 0.02):
            surf, sub, depth = GRASS if pb < patch_thr(0.2) else COARSE, DIRT, 2       # (green climbs the lower faces in patches)
    elif bname == "forest" and pa > patch_thr(0.12) and pb > patch_thr(0.5):
        surf = PODZOL
    elif bname == "plains" and pb > patch_thr(0.05):
        surf = COARSE
    if bname == "wasteland":
        surf, sub, depth = _blight(ctx, x, z, h, pa, pb, drop)
    if P is not None and P["strata"] and wl is None and bname in ("desert", "savanna", "highlands") and h > SEA + 3:
        banded = True                        # the canyon country: every wall shows its coloured layers
    # steep ground: the soil slips off and rock shows (grass stays on the rim of gentler drops)
    if drop >= 3 and wl is None and not banded:
        if bname in ("beach", "tropical_beach", "desert"):
            sub, depth = SANDSTONE, 1
        else:
            sub, depth = rock, 1
            if drop >= 5 or bname in ("mountains", "snowy_peaks", "alpine_meadow"):
                surf = rock if bname != "snowy_peaks" or drop >= 4 else SNOW_BLOCK
    return surf, sub, depth, banded, rock, pa, pb


def generate(ctx, cx, cz):
    """One chunk (terrain2.generate, with this generation's ground, its blight and its towns)."""
    wm = ctx.wm
    seed = ctx.seed
    P = ctx.P
    ch = Chunk(cx, cz)
    x0, z0 = cx * CS, cz * CS
    cols = {}

    def col(lx, lz):
        c = cols.get((lx, lz))
        if c is None:
            c = cols[(lx, lz)] = wm.column(x0 + lx, z0 + lz)
        return c
    for lx in range(-1, CS + 1):
        for lz in range(-1, CS + 1):
            col(lx, lz)
    _hold_water(cols)
    surf_y = [[0] * CS for _ in range(CS)]
    biome_n = [[None] * CS for _ in range(CS)]
    water_lv = [[None] * CS for _ in range(CS)]
    town_col = [[None] * CS for _ in range(CS)]
    biomes = bytearray(CS * CS)
    for lx in range(CS):
        for lz in range(CS):
            h, biome, info = cols[(lx, lz)]
            x, z = x0 + lx, z0 + lz
            bname = BIOMES[biome]
            biome_n[lx][lz] = bname
            biomes[(lx << 4) | lz] = biome
            wl = None
            if info and info.get("water") is not None:
                wl = int(info["water"])
            elif h < WATER:
                wl = WATER
            if info and info.get("site") is not None and info.get("site_k", 1) < 0.02:
                town_col[lx][lz] = info["site"]
            # how far this column stands above its lowest neighbour: the height of its exposed side
            low = min(cols[(lx + 1, lz)][0], cols[(lx - 1, lz)][0], cols[(lx, lz + 1)][0], cols[(lx, lz - 1)][0])
            drop = h - low
            surf, sub, depth, banded, rock, pa, pb = ground(ctx, x, z, h, bname, wl, drop)
            if wl is not None and h < wl:
                if bname == "deep_ocean":
                    surf, sub = GRAVEL, GRAVEL
                elif info and info.get("water") is not None:
                    surf = SAND if hash01(seed, x, z, "rb") < 0.55 else (GRAVEL if hash01(seed, x, z, "rb2") < 0.7 else CLAY)
                    sub = GRAVEL
                else:
                    surf, sub = SAND, SAND
            dsl = 14 + int(hash01(seed, x, z, "dsl") * 4)
            ch.fill_column(lx, lz, 0, 0, BEDROCK)
            ch.fill_column(lx, lz, 1, 1, BEDROCK if hash01(seed, x, z, "bd") < 0.5 else DEEPSLATE)
            top_rock = h - depth
            ch.fill_column(lx, lz, 2, min(dsl, top_rock), DEEPSLATE)
            if top_rock > dsl:
                if drop >= 3 or bname in ("mountains", "snowy_peaks", "alpine_meadow", "highlands", "volcanic"):
                    # strata: bands of rock that show on cliffs and in quarries
                    y = dsl + 1
                    while y <= top_rock:
                        band = int(ctx.n_strata.noise2(x / 140.0, (y + 3) / 9.0) * 3.0 + 3.0) % 6
                        r_ = (rock, rock, STONE, GRANITE if rock != GRANITE else STONE, rock, LIMESTONE if rock == STONE else STONE)[band]
                        y2 = min(top_rock, y + 2 + (band % 3))
                        ch.fill_column(lx, lz, y, y2, r_)
                        y = y2 + 1
                else:
                    ch.fill_column(lx, lz, dsl + 1, top_rock, rock)
            if bname in ("desert",) and wl is None:
                ch.fill_column(lx, lz, max(2, top_rock - 3), top_rock, SANDSTONE)
            if bname in ("beach", "tropical_beach"):
                ch.fill_column(lx, lz, max(2, top_rock - 2), top_rock, SANDSTONE)
            if banded:
                off = int(ctx.n_strata.noise2(x / 60.0, z / 60.0) * 3)
                for y in range(max(dsl + 1, SEA - 6), h):
                    ch.set(lx, y, lz, TERRA_BANDS[((y + off) // 2) % len(TERRA_BANDS)])
            else:
                ch.fill_column(lx, lz, top_rock + 1, h - 1, sub)
            ch.fill_column(lx, lz, h, h, surf)
            if P is not None and info:
                ice = info.get("ice")
                if ice:
                    # an ice sheet or a glacier: packed ice over the rock, snow lying on it in drifts
                    ch.fill_column(lx, lz, max(2, h - ice + 1), h, PACKED_ICE)
                    if pa > patch_thr(0.55):
                        ch.set(lx, h, lz, SNOW_BLOCK)
                    elif pb > patch_thr(0.12):
                        ch.set(lx, h, lz, ICE)
                lava = info.get("lava")
                if lava is not None and lava > h:
                    # a crater's lava lake, on a floor of obsidian and basalt
                    ch.fill_column(lx, lz, max(2, h - 2), h, OBSIDIAN if hash01(seed, x, z, "obs") < 0.6 else BASALT)
                    ch.fill_column(lx, lz, h + 1, min(H - 3, lava), LAVA)
            if wl is None and h <= SEA + 40 and surf in (GRASS, PODZOL, COARSE) and depth > 1:
                # the banks of rivers and lakes: gravel and sand where the water laps
                for ox, oz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    q = cols[(lx + ox, lz + oz)]
                    if q[2] and q[2].get("water") is not None and q[0] < q[2]["water"] and h <= q[2]["water"] + 1:
                        ch.set(lx, h, lz, SAND if pa > 0.05 else GRAVEL if pb > -0.1 else surf)
                        break
            # water: rivers and lakes at their own level; a waterfall curtain pours down from the lip above
            fall = info.get("fall") if info else None
            if wl is not None and wl > h:
                ch.fill_column(lx, lz, h + 1, wl, WATER_B)
                if fall is not None and fall > wl:
                    ch.fill_column(lx, lz, wl + 1, min(H - 2, fall), WATER_B)
                elif bname in FREEZING or (bname in ("taiga", "mountains") and wl > 62):
                    ch.fill_column(lx, lz, wl, wl, ICE)
                elif P is not None and info and info.get("sea_ice"):
                    # a frozen sea: pack ice with floes of packed ice and snow on them
                    ch.set(lx, wl, lz, PACKED_ICE if pb > patch_thr(0.2) else ICE)
                    if pa > patch_thr(0.25) and wl + 1 < H - 2:
                        ch.set(lx, wl + 1, lz, SNOW_LAYER, 1)
            elif bname == "volcanic" and drop <= 1 and ctx.n_lava.noise2(x / 22.0, z / 22.0) > 0.42:
                # a pool of lava in a hollow of the ash fields, rimmed with obsidian
                ch.fill_column(lx, lz, h - 1, h, LAVA)
                ch.set(lx, h - 2, lz, OBSIDIAN)
            # roads and bridges (towns pave their own streets)
            if info and info.get("road") is not None and town_col[lx][lz] is None:
                rd = wm.roads[info["road"]]
                mat = {"asphalt": b("asphalt"), "cobble_road": b("cobble_road"), "gravel": GRAVEL, "path": b("path")}.get(rd.get("mat"), b("path"))
                if info.get("bridge") is not None:
                    by = min(H - 4, info["bridge"])
                    deck = B.PLANKS["oak"] if mat not in (b("asphalt"), b("cobble_road")) else (B.CONCRETE["gray"] if mat == b("asphalt") else STONE_BRICKS)
                    ch.set(lx, by, lz, deck)
                    for yy in range(by + 1, by + 4):
                        ch.set(lx, yy, lz, AIR)
                    if hash01(seed, x // 4, z // 4, "pier") < 0.35 and (x % 4 == 0 and z % 4 == 0):
                        pier = B.LOG["oak"] if deck == B.PLANKS["oak"] else STONE_BRICKS
                        for yy in range(h + 1, by):
                            ch.set(lx, yy, lz, pier)
                else:
                    ch.set(lx, h, lz, mat)
                    for ox, oz in NEIGH:                       # (a half step where the road climbs)
                        q = cols[(lx + ox, lz + oz)]
                        if q[0] == h + 1 and q[2] and q[2].get("road") is not None and q[2].get("bridge") is None:
                            ch.set(lx, h + 1, lz, B.STEP_OF[mat])
                            break
            surf_y[lx][lz] = h
            water_lv[lx][lz] = wl
    ch.biomes = bytes(biomes)
    _caves(ctx, ch, x0, z0, surf_y, water_lv, town_col)
    _seal_shores(ch, cols, surf_y)
    _ores(ctx, ch, cx, cz, biome_n)
    opens = _open_points3(ctx, x0 - OPEN3_PAD, z0 - OPEN3_PAD, x0 + CS - 1 + OPEN3_PAD, z0 + CS - 1 + OPEN3_PAD)
    _vegetation3(ctx, ch, x0, z0, col, cols, surf_y, water_lv, biome_n, opens)
    _cave_life3(ctx, ch, x0, z0, cols, surf_y, opens)
    blighted(ctx, ch, x0, z0, cols, surf_y, water_lv, biome_n)
    wild4.titans(ctx, ch, x0, z0, surf_y)
    wild4.grow(ctx, ch, x0, z0, cols, surf_y, water_lv, biome_n)
    towns(ctx, ch, x0, z0, cols, surf_y, biome_n)
    _pois(ctx, ch, x0, z0)
    wilds4.stamp(ctx, ch, x0, z0)
    if ctx.P is not None and (ctx.P["arches"] or ctx.P["hoodoos"] or ctx.P["stacks"]):
        _formations(ctx, ch, x0, z0)
    snow(ctx, ch, x0, z0, biome_n, water_lv)
    wild4.spawns(ctx, ch, x0, z0, cols, surf_y, water_lv, biome_n)
    ch.recompute_heightmap()
    ch.generated = True
    ch.dirty = False
    return ch


# ================================================================================================ the machine blight
def _blight(ctx, x, z, h, pa, pb, drop):
    """What the ground is made of where the land has turned: (surface, under it, how deep)."""
    if drop >= 4:
        return BLIGHT_BONE if pb > patch_thr(0.2) else BLIGHT_HIDE, BLIGHT_HIDE, 2
    if pa > patch_thr(0.22):
        return BLIGHT_HIDE, BLIGHT_HIDE, 2
    if pb > patch_thr(0.1):
        return BLIGHT_SINEW, BLIGHT_HIDE, 2
    if pa < patch_thr(0.8):
        return CRACKED, CRACKED, 3
    return ASH, CRACKED, 3


def blighted(ctx, ch, x0, z0, cols, surf_y, water_lv, biome_n):
    """The great dead things of the blight (blight4.py), where a chunk has any of it near."""
    from . import blight4
    blight4.stamp(ctx, ch, x0, z0)


# ================================================================================================ towns
# what holds up a bank and what a lot is built up on, by the people
HOLD = {"hearth": "cobblestone", "iron": "bricks", "sun": "sandstone_bricks", "frost": "stone_bricks", "verdant": "mossy_cobblestone", "aurelian": "limestone_bricks", "meridian": "concrete_gray",
        "ashen": "rusted_iron", "stone": "basalt_bricks", "neo": "stone_bricks", "elder": "ancient_bricks"}
RAIL = {"hearth": ("iron_rail", "oak"), "iron": ("iron_rail", "cast_iron"), "sun": ("balustrade", "sandstone"), "frost": ("iron_rail", "pine"), "verdant": ("iron_rail", "bamboo"),
        "aurelian": ("balustrade", "limestone"), "meridian": ("iron_rail", "steel"), "ashen": ("iron_rail", "rust"), "stone": ("balustrade", "granite"), "neo": ("iron_rail", "black_lacquer"),
        "elder": ("balustrade", "ancient")}
YARD = {"slum": COARSE, "industrial": GRAVEL}
TOWN_COVER = ((TALL_GRASS, 0.13), (FLOWER, 0.02), (FERN, 0.012))


def towns(ctx, ch, x0, z0, cols, surf_y, biome_n):
    """Every town that reaches this chunk: its ground, its streets and bridges, its buildings, the things in its streets."""
    x1, z1 = x0 + CS - 1, z0 + CS - 1
    for tid, ov in (ctx.overrides or {}).items():             # (a village founded since this process started: sim/founding.py)
        rec = (ov.get("@town") or {}).get("record")
        if rec is not None:
            if tid not in ctx.town_by_id:
                ctx.towns.append(rec)
            ctx.town_by_id[tid] = rec
            for i, t in enumerate(ctx.towns):
                if t["id"] == tid and t is not rec and t.get("r") != rec.get("r"):
                    ctx.towns[i] = rec
    for t in ctx.towns:
        R = t["r"] * 1.24 + 46
        if t["x"] + R < x0 or t["x"] - R > x1 or t["z"] + R < z0 or t["z"] - R > z1:
            continue
        plan, plots = T1.town_plot_list(ctx, t["id"])
        if "sy" not in plan:
            continue
        _ground4(ctx, ch, x0, z0, cols, surf_y, biome_n, t, plan, plots)
        lie = lie_of(t)
        for pl in plots:
            if not pl.get("spec") or pl.get("demolished"):
                continue
            if pl["x0"] - 30 > x1 or pl["x1"] + 30 < x0 or pl["z0"] - 30 > z1 or pl["z1"] + 30 < z0:
                continue
            bp = ctx.blueprint(pl["key"], pl)
            if bp is None:
                continue
            wb = bp.meta["wbox"]
            if wb[0] > x1 or wb[3] < x0 or wb[2] > z1 or wb[5] < z0:
                continue
            y = pl.get("y")
            if y is None:
                y = lie.y((pl["x0"] + pl["x1"]) / 2.0, (pl["z0"] + pl["z1"]) / 2.0)
            T1._stamp(ch, bp, pl["x0"], y, pl["z0"], pl["rot"], x0, z0, pl.get("progress"), owner_key=pl["key"], subst=pl.get("subst"), order=pl.get("order"), top=H - 2)
        _streets_clear(ch, x0, z0, plan)
        for pl in plots:
            if pl.get("spec") and not pl.get("demolished") and pl.get("progress") is None and not pl["spec"].get("ruined") and pl.get("y") is not None \
                    and pl["x0"] - 3 <= x1 and pl["x1"] + 3 >= x0 and pl["z0"] - 3 <= z1 and pl["z1"] + 3 >= z0:
                _feet(ch, x0, z0, pl, ctx.blueprint(pl["key"], pl))
        for f in plan["features"]:
            if f["x"] < x0 - 8 or f["x"] > x1 + 8 or f["z"] < z0 - 8 or f["z"] > z1 + 8:
                continue
            _feature4(ch, x0, z0, f)


RAILS = frozenset(KID[k] for k, _m in RAIL.values()) | {KID["iron_rail"]}


PILASTERS = frozenset(KID[k] for k in ("pilaster", "buttress"))
PILLARS = PILASTERS | {KID[k] for k in ("column", "post", "downpipe")}


def _feet(ch, x0, z0, pl, bp):
    """The ground about a house may lie lower than its floor: what stands against its walls there begins on a corbel at the height of the
    floor; a post, a column and a rain pipe go down to the ground."""
    if bp is None:
        return
    feet = bp.meta.get("feet4")
    if feet is None:
        feet = bp.meta["feet4"] = [(x, z) for (x, y, z), v in bp.blocks.items() if y == 1 and v[0] in PILLARS and not (0 <= x < bp.w and 0 <= z < bp.d)]
    for (x, z) in feet:
        a, c = rotate_xz(x, z, bp.w, bp.d, pl["rot"])
        lx, lz, y = pl["x0"] + a - x0, pl["z0"] + c - z0, pl["y"] + 1
        if not (0 <= lx < CS and 0 <= lz < CS):
            continue
        k = ch.get(lx, y, lz)
        if k not in PILLARS:
            continue
        low = y - 1
        while low > y - 12 and (ch.get(lx, low, lz) == AIR or B.REPLACEABLE[ch.get(lx, low, lz)] and ch.get(lx, low, lz) != WATER_B):
            low -= 1
        if low == y - 1:
            continue
        m = ch.get_meta(lx, y, lz)
        if k in PILASTERS:
            ch.set(lx, y, lz, KID["corbel"], m)
        elif low > y - 12:
            for yy in range(low + 1, y):
                ch.set(lx, yy, lz, k, m)


def _streets_clear(ch, x0, z0, plan):
    """A street is a street: what a house on a slope puts out over it at the height of a head - a band, a sill, the tub by a door that
    is a storey higher - is not there, and the paving is whole under it.  (What reaches out higher up stays; but nothing hangs in the
    air that ought to stand: a pillar against the wall begins above the street on a corbel, any other is not there at all.)"""
    streets, sy, bridge, kit = plan["streets"], plan["sy"], plan["bridge"], B.IS_KIT
    for lx in range(CS):
        for lz in range(CS):
            c = (x0 + lx, z0 + lz)
            mat = streets.get(c)
            if mat is None or c in bridge or c not in sy or sy[c] is None:
                continue
            y, half = sy[c] >> 1, sy[c] & 1
            if kit[ch.get(lx, y - 1, lz)]:
                ch.set(lx, y - 1, lz, DIRT)
            if kit[ch.get(lx, y, lz)]:
                ch.set(lx, y, lz, mat)
            if half and kit[ch.get(lx, y + 1, lz)]:
                ch.set(lx, y + 1, lz, B.STEP_OF.get(mat, B.SLAB["stone"]))
            last = AIR
            for yy in range(y + 1 + half, y + 4 + half):
                cur = last = ch.get(lx, yy, lz)
                if kit[cur] and cur not in RAILS:
                    ch.set(lx, yy, lz, AIR)
            yy = y + 4 + half
            if last in PILLARS and ch.get(lx, yy, lz) == last:
                if last in PILASTERS and ch.get(lx, yy + 1, lz) == last:
                    ch.set(lx, yy, lz, KID["corbel"], ch.get_meta(lx, yy, lz))
                else:
                    while yy < H - 1 and ch.get(lx, yy, lz) == last:
                        ch.set(lx, yy, lz, AIR)
                        yy += 1


def _ground4(ctx, ch, x0, z0, cols, surf_y, biome_n, t, plan, plots):
    """Bring the land to the levels of the town: streets, steps, pavements and lots, the walls that hold them, bridges."""
    streets, sy, bridge = plan["streets"], plan["sy"], plan["bridge"]
    cult = plan["culture"]
    hold = b(HOLD.get(cult, "cobblestone"))
    lv = {}
    for lx in range(-1, CS + 1):
        for lz in range(-1, CS + 1):
            c = (x0 + lx, z0 + lz)
            m = streets.get(c)
            if m is not None:
                lv[(lx, lz)] = (sy.get(c, 2 * plan["y"]), 1, m)
    for pl in plots:
        if not pl.get("spec") or pl.get("demolished"):
            continue
        p = pl.get("pad") or [pl["x0"] - 1, pl["z0"] - 1, pl["x1"] + 1, pl["z1"] + 1]
        if p[0] > x0 + CS or p[2] < x0 - 1 or p[1] > z0 + CS or p[3] < z0 - 1:
            continue
        y = pl.get("y")
        if y is None:
            y = lie_of(t).y((pl["x0"] + pl["x1"]) / 2.0, (pl["z0"] + pl["z1"]) / 2.0)
        yard = YARD.get(pl.get("district"))
        for lx in range(max(-1, p[0] - x0), min(CS, p[2] - x0) + 1):
            for lz in range(max(-1, p[1] - z0), min(CS, p[3] - z0) + 1):
                if (lx, lz) not in lv:
                    lv[(lx, lz)] = (2 * y, 2, yard)
    yard = plan.get("yard")
    if yard:
        for lx in range(-1, CS + 1):
            for lz in range(-1, CS + 1):
                y = yard.get((x0 + lx, z0 + lz))
                if y is not None:
                    had = lv.get((lx, lz))
                    if had is None or had[1] != 1:
                        lv[(lx, lz)] = (2 * y, 3, had[2] if had else None)      # (ground banked so that there is a way out of it)
    if not lv:
        # (nothing laid here: the open ground between and round the blocks gets its grass)
        _green(ctx, ch, x0, z0, cols, surf_y, None)
        return
    rk, rm = RAIL.get(cult, ("iron_rail", "oak"))
    rail_id, rail_v = KID[rk], K.MAT_ID[rm]
    for lx in range(CS):
        for lz in range(CS):
            q = lv.get((lx, lz))
            h = cols[(lx, lz)][0]
            if q is None:
                # natural ground beside something laid lower: its face is held by a wall
                low = min([(lv[n][0] >> 1) for n in ((lx + dx, lz + dz) for dx, dz in NEIGH) if n in lv] or [h])
                if h - low >= 2 and h - low < 40:
                    for yy in range(max(2, low), h):
                        if ch.get(lx, yy, lz) not in (AIR, WATER_B):
                            ch.set(lx, yy, lz, hold)
                continue
            s, kind, mat = q
            y, half = s >> 1, s & 1
            c = (x0 + lx, z0 + lz)
            if c in bridge:
                ch.set(lx, y, lz, mat)
                if half:
                    ch.set(lx, y + 1, lz, B.STEP_OF.get(mat, B.SLAB["stone"]))
                for yy in range(y + 1 + half, y + 6):
                    ch.set(lx, yy, lz, AIR)
                edge = [f for f, (dx, dz) in enumerate(NEIGH) if (c[0] + dx, c[1] + dz) not in streets]
                if ch.get(lx, y - 1, lz) in (AIR, WATER_B) and (edge or (c[0] + c[1]) % 7 == 0):
                    ch.set(lx, y - 1, lz, hold)
                if c[0] % 7 == 0 and c[1] % 7 in (0, 1) or edge and (c[0] + c[1]) % 9 == 0:       # piers
                    for yy in range(y - 1, 1, -1):
                        if ch.get(lx, yy, lz) not in (AIR, WATER_B, ICE):
                            break
                        ch.set(lx, yy, lz, hold)
                if len(edge) == 1 and not half and sum(1 for dx, dz in NEIGH if (c[0] - 2 * NEIGH[edge[0]][0] + 0 * dx, c[1] - 2 * NEIGH[edge[0]][1]) in streets):
                    ch.set(lx, y + 1, lz, rail_id, K.meta((edge[0] + 2) & 3, rail_v))
                continue
            if h > y:
                for yy in range(y + 1, h + 1):
                    ch.set(lx, yy, lz, AIR)
            for yy in range(max(h, y) + 1, y + 7):
                cur = ch.get(lx, yy, lz)
                if cur != AIR and (B.REPLACEABLE[cur] or cur in LEAF_IDS or cur in LOGS or cur in (WATER_B, SNOW_LAYER)):
                    ch.set(lx, yy, lz, AIR)
            deep = y - h
            for yy in range(y - 1, min(h, y - 4) - 1, -1):    # whatever is under it is made whole: earth, or courses of stone
                if yy < 2:
                    break
                if yy > h or ch.get(lx, yy, lz) in (AIR, WATER_B, LAVA) or B.REPLACEABLE[ch.get(lx, yy, lz)]:
                    ch.set(lx, yy, lz, hold if deep >= 2 else DIRT)
            if mat is None:
                mat = SURF.get(biome_n[lx][lz], (GRASS,))[0]
                if mat in (SNOW_BLOCK, STONE, SAND, RED_SAND) and biome_n[lx][lz] not in ("desert", "badlands", "beach", "tropical_beach", "snowy_peaks"):
                    mat = GRASS
            ch.set(lx, y, lz, mat)
            if half:
                ch.set(lx, y + 1, lz, B.STEP_OF.get(mat, B.SLAB["stone"]))
            # its own face, where the ground falls away beside it
            low = y
            side = None
            for f, (dx, dz) in enumerate(NEIGH):
                n = lv.get((lx + dx, lz + dz))
                ny = (n[0] >> 1) if n is not None else cols[(lx + dx, lz + dz)][0]
                if ny < low:
                    low, side = ny, f
            if y - low >= 2:
                for yy in range(max(2, low), y):
                    if ch.get(lx, yy, lz) not in (WATER_B,):
                        ch.set(lx, yy, lz, hold)
                if kind == 2:
                    ch.set(lx, y, lz, hold)
                # (a rail along the top; behind a house already where one would only just not get up again)
                if y - low >= (2 if kind == 2 else 3) and not half and ch.get(lx, y + 1, lz) == AIR and (kind == 2 or streets.get((c[0] - NEIGH[side][0], c[1] - NEIGH[side][1])) is not None):
                    ch.set(lx, y + 1, lz, rail_id, K.meta((side + 2) & 3, rail_v))
            surf_y[lx][lz] = y
    _green(ctx, ch, x0, z0, cols, surf_y, lv)


def _green(ctx, ch, x0, z0, cols, surf_y, lv):
    """Grass and a few flowers on the open ground inside a town (the wild cover keeps out of towns)."""
    seed = ctx.seed
    for lx in range(CS):
        for lz in range(CS):
            if lv is not None and (lx, lz) in lv:
                continue
            info = cols[(lx, lz)][2]
            if not info or info.get("site") is None or info.get("road") is not None:
                continue
            h = cols[(lx, lz)][0]
            if ch.get(lx, h, lz) not in (GRASS, PODZOL, DRY_GRASS) or ch.get(lx, h + 1, lz) != AIR:
                continue
            r = hash01(seed, x0 + lx, z0 + lz, "tg4")
            for bid, p in TOWN_COVER:
                r -= p
                if r < 0.0:
                    ch.set(lx, h + 1, lz, bid, int(hash01(seed, (x0 + lx) // 9, (z0 + lz) // 9, "tgh") * 64) if bid == FLOWER else 0)
                    break


def _feature4(ch, x0, z0, f):
    """A thing of the streets or the courts, on its own level."""
    y = f.get("y", 64)
    k = f["type"]
    fx, fz = f["x"], f["z"]

    def put(wx, wy, wz, bid, meta=0, soft=False):
        lx, lz = wx - x0, wz - z0
        if 0 <= lx < CS and 0 <= lz < CS and 1 <= wy < H - 1:
            if soft and ch.get(lx, wy, lz) != AIR and not B.REPLACEABLE[ch.get(lx, wy, lz)]:
                return
            ch.set(lx, wy, lz, bid, meta)
    if k == "set":
        for (dx, dy, dz, bid, meta) in f["b"]:
            put(fx + dx, y + dy, fz + dz, bid, meta, soft=dy > 0)
        for (dx, dy, dz) in f.get("open") or ():
            if 0 <= fx + dx - x0 < CS and 0 <= fz + dz - z0 < CS and ch.get(fx + dx - x0, y + dy, fz + dz - z0) in RAILS:
                put(fx + dx, y + dy, fz + dz, AIR)
    elif k == "street_tree":
        rng = random.Random(f.get("seed", 0))
        wood, leaf = T2.STREET_TREE.get(f.get("tree"), ("oak", "oak"))
        log, lv = B.LOG[wood], B.LEAVES[leaf]
        put(fx, y, fz, b("dirt"))
        n = rng.randint(4, 6)
        for i in range(1, n + 1):
            put(fx, y + i, fz, log, 0, True)
        r = 1 if n < 5 else 2
        for dy, rr in ((n - 1, r), (n, r), (n + 1, 1), (n + 2, 1 if r > 1 else 0)):
            for dx in range(-rr, rr + 1):
                for dz in range(-rr, rr + 1):
                    if abs(dx) == rr and abs(dz) == rr and (rr > 1 or rng.random() < 0.5) or (dx == 0 and dz == 0 and dy <= n):
                        continue
                    put(fx + dx, y + dy, fz + dz, lv, 0, True)
    elif k == "tree":
        rng = random.Random(f.get("seed", 0))
        for (dx, dy, dz, blk, meta) in flora.tree(f.get("tree", "oak"), rng, 12):
            put(fx + dx, y + 1 + dy, fz + dz, blk, meta, soft=True)
    else:
        T2._town_feature(ch, x0, z0, y, f)


# ================================================================================================ snow
def snow(ctx, ch, x0, z0, biome_n, water_lv):
    """In the snowy lands, and on the high faces above the snow line, snow lies on everything."""
    ids = ch.ids
    for lx in range(CS):
        for lz in range(CS):
            bname = biome_n[lx][lz]
            if bname not in SNOWY and bname not in ("alpine_meadow", "mountains", "taiga", "giant_taiga"):
                continue
            base = ((lx << 4) | lz) * H
            line = None if bname in SNOWY else 116 + int(6 * ctx.n_snow.noise2((x0 + lx) / 19.0, (z0 + lz) / 19.0))
            for y in range(H - 2, 1, -1):
                cur = ids[base + y]
                if cur == AIR:
                    continue
                if line is not None and y < line:
                    break
                if cur in (TALL_GRASS, GRASS_TIP, FERN, FLOWER, LITTER) or cur in T2.SOFT and cur != SNOW_LAYER:
                    ch.set(lx, y, lz, SNOW_LAYER, 1)
                    if cur == GRASS_TIP:
                        ch.set(lx, y - 1, lz, SNOW_LAYER, 1)
                        ch.set(lx, y, lz, AIR)
                    break
                if cur in (SNOW_LAYER, WATER_B, ICE, LAVA):
                    break
                if B.OPAQUE[cur] and B.SHAPE[cur] == "cube" or cur in LEAF_IDS:
                    ch.set(lx, y + 1, lz, SNOW_LAYER, 2 if bname == "snowy_peaks" and cur not in LEAF_IDS else 1)
                break


assert BI and SCRAP and MOSS and MUD and Chunk
