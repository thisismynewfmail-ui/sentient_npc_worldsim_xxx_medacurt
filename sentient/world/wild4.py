"""What grows wild in a world of generation 4, beside what already grew (terrain2._vegetation3, flora.py).

  * the small plants with a shape of their own (kit.py, "what grows wild"; web/js/kit/wild.js): agaves and barrel cactus in the dry
    country, leaves one could sleep under in the jungle, toadstools in the deep woods, thistles on the heights, shells on the strand,
    crystals in the caves - and in the machine blight wire reeds, rib ferns, lamp bulbs that light themselves, sacs that breathe,
    watchweed that turns to whoever passes, in thickets, with veins creeping between them over the ground;
  * what grows under water: kelp forests in the cold seas, reefs of coral, fans, sponges and anemones in the warm, clams with something
    in them, weed in the rivers and the lakes;
  * the titans: here and there, one to a wide stretch of country, a tree that was old when the first people came.  Fifty, sixty blocks
    of redwood with a room in its foot and a stair somebody nailed round it to a lookout; an oak whose limbs are each a tree; a kapok
    on fins higher than a house; a baobab with a door; a cherry like a cloud.  They are seen from far off (ai/landscape.py) and
    walked to.

Pure functions of (seed, map), like everything the chunk generator does.
"""
import math
import random
from collections import OrderedDict

from ..core.rng import hash64, hash01
from . import blocks as B, kit as K
from .blight4 import Dead, _busy
from .chunk import CS, H
from .worldmap import BIOMES, WATER

b = B.bid
KID = B.KIT_ID
AIR, WATER_B = 0, b("water")
SOFT = {AIR} | {b(n) for n in ("tall_grass", "fern", "grass_tip", "dead_bush", "leaf_litter", "pebbles", "moss_carpet") if n in B.BY_NAME}
EARTH = {b(n) for n in ("grass", "dirt", "coarse_dirt", "podzol", "sand", "red_sand", "gravel", "mud", "clay", "moss_block", "dry_grass", "mycelium", "stone", "terracotta_orange", "terracotta_yellow",
                        "terracotta_cream", "terracotta_brown", "terracotta_red", "snow_block")}
ROTTEN = {b(n) for n in ("blight_hide", "blight_sinew", "blight_bone", "cracked_earth", "ash", "slag", "coarse_dirt")}
ROCK = {b(n) for n in ("stone", "deepslate", "granite", "basalt", "limestone", "marble")}
LOGS, LEAF = set(B.LOG.values()), set(B.LEAVES.values())
VINE, LADDER = b("vine"), b("ladder")

# biome -> [(kind, how many to a column, how much they keep together)]
LAND = {
    "desert": (("barrel_cactus", 0.0075, 0.3), ("agave", 0.005, 0.2)), "savanna": (("agave", 0.006, 0.35), ("thistle", 0.002, 0.2)), "badlands": (("agave", 0.007, 0.3), ("barrel_cactus", 0.008, 0.3)),
    "jungle": (("broadleaf", 0.045, 0.3), ("toadstools", 0.004, 0.0)), "bamboo_forest": (("broadleaf", 0.016, 0.3),), "swamp": (("toadstools", 0.012, 0.3), ("broadleaf", 0.007, 0.3)),
    "dark_forest": (("toadstools", 0.02, 0.35),), "forest": (("toadstools", 0.005, 0.3), ("thistle", 0.0025, 0.2)), "birch_forest": (("toadstools", 0.004, 0.3),), "autumn_forest": (("toadstools", 0.014, 0.35),),
    "giant_taiga": (("toadstools", 0.013, 0.35),), "taiga": (("toadstools", 0.005, 0.3),), "highlands": (("thistle", 0.017, 0.35),), "meadow": (("thistle", 0.006, 0.3),), "plains": (("thistle", 0.004, 0.35),),
    "alpine_meadow": (("thistle", 0.009, 0.3),), "beach": (("beach_shells", 0.011, 0.0), ("starfish", 0.002, 0.0)), "tropical_beach": (("beach_shells", 0.013, 0.0), ("starfish", 0.007, 0.0)),
}
# a thicket of the blight: what stands in it, by weight
THICKET = (("wire_reed", 46), ("rib_fern", 20), ("vein_mat", 16), ("lamp_bulb", 5), ("lung_sac", 4), ("watchweed", 5), ("tooth_lily", 4), ("spore_stack", 1.2))
_T_SUM = float(sum(w for _k, w in THICKET))
REEF = (("branch_coral", 30), ("fan_coral", 16), ("brain_coral", 14), ("sea_anemone", 14), ("sea_sponge", 12), ("seagrass", 18), ("giant_clam", 1.6))
_R_SUM = float(sum(w for _k, w in REEF))


def _pick(table, total, r):
    r *= total
    for k, w in table:
        r -= w
        if r <= 0:
            return k
    return table[-1][0]


def _meta(seed, x, z, salt="k"):
    v = hash64(seed, "wild4", salt, x, z)
    return K.meta(v & 3, (v >> 4) % K.FORMS)


def grow(ctx, ch, x0, z0, cols, surf_y, water_lv, biome_n):
    """The small things: on the land, in the blight, under the water and in the rock beneath a chunk."""
    seed = ctx.seed
    n1, n2 = ctx.n_patch, ctx.n_patch2
    warm = None
    rotten = False
    for lx in range(CS):
        x = x0 + lx
        for lz in range(CS):
            z = z0 + lz
            bname, wl, info = biome_n[lx][lz], water_lv[lx][lz], cols[(lx, lz)][2]
            if info and (info.get("road") is not None or info.get("site") is not None and info.get("site_k", 1.0) < 0.7 or info.get("lava") is not None):
                continue
            y = surf_y[lx][lz]
            if wl is not None:
                d = wl - y
                if d < 2 or ch.get(lx, wl, lz) != WATER_B:
                    continue
                if warm is None:
                    f = ctx.wm.slow_fields(x0 + 8, z0 + 8)
                    warm = float(f[2]) if f else 0.5
                _under_water(ctx, ch, lx, lz, x, z, y, wl, d, bname, warm, n1, n2)
                continue
            if bname == "wasteland":
                rotten = True
                p = n1.noise2(x / 13.0 + 300.0, z / 13.0 - 120.0) + 0.35 * n2.noise2(x / 5.0, z / 5.0)
                r = hash01(seed, x, z, "blt4")
                if r > (0.34 if p > 0.42 else 0.12 if p > 0.24 else 0.014):
                    continue
                if ch.get(lx, y, lz) not in ROTTEN or ch.get(lx, y + 1, lz) not in SOFT or ch.get(lx, y + 2, lz) != AIR:
                    continue
                k = _pick(THICKET, _T_SUM, hash01(seed, x, z, "blk4"))
                if K.BY_KIND[k]["tall"] and ch.get(lx, y + 3, lz) != AIR:
                    k = "wire_reed"
                ch.set(lx, y + 1, lz, KID[k], _meta(seed, x, z))
                continue
            for (k, dens, clump) in LAND.get(bname, ()):
                r = hash01(seed, x, z, k)
                if r > dens * 3.4:
                    continue
                if clump:
                    p = n2.noise2(x / 17.0 + 60.0, z / 17.0 + 35.0)
                    if r > dens * (3.4 if p > clump else 0.35):
                        continue
                elif r > dens:
                    continue
                if ch.get(lx, y, lz) in EARTH and ch.get(lx, y + 1, lz) in SOFT and ch.get(lx, y + 2, lz) in SOFT:
                    ch.set(lx, y + 1, lz, KID[k], _meta(seed, x, z))
                    if ch.get(lx, y + 2, lz) != AIR:
                        ch.set(lx, y + 2, lz, AIR)                      # (the upper half of the grass that stood there)
                    break
    if rotten:
        _hang(ctx, ch, x0, z0, surf_y, biome_n)
    _crystals(ctx, ch, x0, z0, surf_y, water_lv)


def _under_water(ctx, ch, lx, lz, x, z, y, wl, d, bname, warm, n1, n2):
    seed = ctx.seed
    if ch.get(lx, y, lz) in (AIR, WATER_B) or ch.get(lx, y + 1, lz) != WATER_B:
        return
    r = hash01(seed, x, z, "wet4")
    m = _meta(seed, x, z, "w")
    if bname in ("ocean", "deep_ocean", "beach", "tropical_beach"):
        p = n1.noise2(x / 21.0 - 400.0, z / 21.0 + 90.0) + 0.3 * n2.noise2(x / 6.0 + 9.0, z / 6.0)
        if warm > 0.5 and 3 <= d <= 15:
            if r < (0.5 if p > 0.34 else 0.12 if p > 0.16 else 0.02):
                ch.set(lx, y + 1, lz, KID[_pick(REEF, _R_SUM, hash01(seed, x, z, "reef4"))], m)
        elif warm <= 0.62 and 4 <= d <= 24:
            if p > 0.2 and r < 0.2:
                top = min(d - 2, 3 + int(hash01(seed, x, z, "klp") * 15))
                for k in range(top):
                    if ch.get(lx, y + 1 + k, lz) != WATER_B:
                        break
                    ch.set(lx, y + 1 + k, lz, KID["kelp"], m)
            elif r < 0.05:
                ch.set(lx, y + 1, lz, KID["seagrass"], m)
        elif r < 0.012:
            ch.set(lx, y + 1, lz, KID["sea_sponge" if r < 0.006 else "sea_anemone" if r < 0.0105 else "giant_clam"], m)
        return
    p = n2.noise2(x / 9.0 + 77.0, z / 9.0 - 14.0)
    if r < (0.22 if p > 0.25 else 0.025):
        for k in range(min(d - 1, 1 + int(hash01(seed, x, z, "pnd") * 4))):
            if ch.get(lx, y + 1 + k, lz) != WATER_B:
                break
            ch.set(lx, y + 1 + k, lz, KID["pond_weed"], m)


def _hang(ctx, ch, x0, z0, surf_y, biome_n):
    """Gut let down from under whatever roofs there are in the blight."""
    seed = ctx.seed
    roof = {b("blight_hide"), b("blight_sinew"), b("blight_bone")}
    for lx in range(CS):
        for lz in range(CS):
            if biome_n[lx][lz] != "wasteland" or hash01(seed, x0 + lx, z0 + lz, "gut4") > 0.11:
                continue
            y0 = surf_y[lx][lz]
            for y in range(y0 + 5, min(H - 4, y0 + 60)):
                if ch.get(lx, y, lz) in roof and ch.get(lx, y - 1, lz) == AIR and ch.get(lx, y - 4, lz) == AIR:
                    n = 1 + int(hash01(seed, x0 + lx, z0 + lz, "gut5") * 5)
                    for k in range(1, n + 1):
                        if ch.get(lx, y - k, lz) != AIR or ch.get(lx, y - k - 3, lz) != AIR:
                            break
                        ch.set(lx, y - k, lz, KID["hanging_gut"], _meta(seed, x0 + lx, z0 + lz, "g"))
                    break


def _crystals(ctx, ch, x0, z0, surf_y, water_lv):
    """Clusters of crystal on the floors of the caves."""
    rng = random.Random(hash64(ctx.seed, "cryst4", ch.cx, ch.cz))
    if rng.random() > 0.55:
        return
    for _ in range(12):
        lx, lz = rng.randint(1, 14), rng.randint(1, 14)
        hi = surf_y[lx][lz] - 9
        if hi < 10:
            continue
        y = rng.randint(6, hi)
        while y > 5 and ch.get(lx, y, lz) == AIR and ch.get(lx, y - 1, lz) == AIR:
            y -= 1
        if ch.get(lx, y, lz) != AIR or ch.get(lx, y - 1, lz) not in ROCK or ch.get(lx, y + 1, lz) != AIR:
            continue
        form = rng.randrange(K.FORMS)
        for _k in range(rng.randint(3, 8)):
            ax, az = lx + rng.randint(-2, 2), lz + rng.randint(-2, 2)
            if 0 <= ax < CS and 0 <= az < CS:
                for yy in (y, y - 1, y + 1):
                    if ch.get(ax, yy, az) == AIR and ch.get(ax, yy - 1, az) in ROCK:
                        ch.set(ax, yy, az, KID["crystal_cluster"], K.meta(rng.randrange(4), (form + rng.randrange(3)) % K.FORMS))
                        break
        return


# ================================================================================================ who lives where
FAUNA4 = {
    "plains": [("bison", 2.2), ("deer", 2), ("horse", 2), ("rabbit", 2), ("boar", 1), ("fox", 1), ("pheasant", 1), ("duck", 0.8)], "meadow": [("rabbit", 3), ("deer", 2), ("bee", 2), ("pheasant", 2), ("horse", 1), ("fox", 1), ("duck", 0.8)],
    "forest": [("deer", 3), ("squirrel", 2), ("boar", 2), ("fox", 1.5), ("owl", 1), ("wolf", 1), ("rabbit", 1), ("pheasant", 1), ("otter", 0.5), ("bear", 0.5)], "birch_forest": [("deer", 3), ("rabbit", 2), ("squirrel", 2), ("fox", 1), ("pheasant", 1), ("boar", 1)],
    "dark_forest": [("wolf", 2), ("owl", 1.5), ("bear", 1), ("spider", 1), ("boar", 1), ("deer", 1), ("fox", 1)], "taiga": [("elk", 2), ("deer", 2), ("fox", 2), ("owl", 1), ("wolf", 1), ("bear", 1), ("snow_hare", 1), ("otter", 0.5)],
    "tundra": [("snow_hare", 3), ("white_fox", 1), ("wolf", 1), ("polar_bear", 1), ("elk", 1), ("yak", 0.5), ("seal", 0.5)], "mountains": [("mountain_goat", 2), ("goat", 2), ("eagle", 1.2), ("marmot", 1), ("wolf", 1), ("yak", 0.5)],
    "desert": [("camel", 2), ("scorpion", 2), ("vulture", 1), ("rabbit", 0.5)], "savanna": [("zebra", 2.4), ("elephant", 1.2), ("giraffe", 1.5), ("lion", 1), ("boar", 1), ("vulture", 1), ("horse", 0.5), ("camel", 0.3)],
    "jungle": [("parrot", 3), ("frog", 2), ("jaguar", 1), ("boar", 1), ("elephant", 0.6), ("pheasant", 0.5), ("crocodile", 0.4)], "swamp": [("frog", 3), ("crane", 2), ("duck", 1.5), ("crocodile", 1), ("lamp_moth", 0.8), ("boar", 1)],
    "wasteland": [("husk_stag", 1.8), ("lamp_moth", 1.6), ("scavenger_rat", 1.6), ("wire_crane", 1.2), ("seam_tick", 1.1), ("plate_tortoise", 1), ("rad_hound", 0.8), ("vulture", 0.6)],
    "beach": [("gull", 2.4), ("crab", 2), ("seal", 1), ("crane", 0.4)], "tropical_beach": [("crab", 3), ("gull", 2), ("sea_turtle", 1.6), ("parrot", 1)], "river": [("fish", 3), ("duck", 0.6)], "ocean": [("fish", 5), ("dolphin", 1), ("jellyfish", 1.2), ("shark", 0.6)],
    "deep_ocean": [("fish", 3), ("whale", 0.8), ("dolphin", 1), ("jellyfish", 1), ("shark", 0.8)], "snowy_peaks": [("mountain_goat", 2), ("goat", 1), ("eagle", 0.8), ("snow_hare", 0.5)],
    "autumn_forest": [("boar", 3), ("deer", 2), ("squirrel", 2), ("pheasant", 2), ("fox", 1), ("rabbit", 1), ("owl", 0.6), ("bear", 0.5), ("wolf", 0.4)], "cherry_grove": [("crane", 3), ("rabbit", 2), ("deer", 1), ("bee", 1), ("pheasant", 1), ("fox", 0.5)],
    "snowy_taiga": [("snow_hare", 3), ("white_fox", 2), ("elk", 1), ("wolf", 1)], "giant_taiga": [("elk", 3), ("deer", 1), ("squirrel", 1), ("owl", 1), ("bear", 1), ("wolf", 1), ("fox", 1)],
    "alpine_meadow": [("mountain_goat", 3), ("marmot", 3), ("eagle", 1), ("yak", 1), ("bee", 0.5), ("goat", 0.5)], "badlands": [("camel", 2), ("scorpion", 2), ("vulture", 1), ("horse", 0.5)],
    "highlands": [("yak", 2), ("mountain_goat", 2), ("bison", 0.8), ("eagle", 0.8), ("horse", 1), ("deer", 1), ("marmot", 1), ("rabbit", 1), ("wolf", 0.4)], "volcanic": [("ember_lizard", 3), ("scorpion", 1), ("vulture", 0.4)],
    "bamboo_forest": [("red_panda", 3), ("pheasant", 2), ("frog", 1), ("boar", 1), ("parrot", 0.5)],
}
DEEP = {"whale": 9, "shark": 5, "dolphin": 4, "jellyfish": 4}          # how much water they want under the surface


def spawns(ctx, ch, x0, z0, cols, surf_y, water_lv, biome_n):
    """A chunk is home to a group of its country's animals now and then, sometimes to a second of another kind; its water to a shoal, or
    to something larger.  (The records are generation 2's: the creature simulation takes them once.)"""
    from . import terrain2 as T2
    FA = T2.FA
    rng = random.Random(hash64(ctx.seed, "fauna4", ch.cx, ch.cz))
    gkey = "%d,%d" % (ch.cx, ch.cz)

    def info_at(x, z):
        lx, lz = int(math.floor(x)) - x0, int(math.floor(z)) - z0
        c = cols.get((lx, lz)) if 0 <= lx < CS and 0 <= lz < CS else None
        return c[2] if c is not None else ctx.wm.column(int(math.floor(x)), int(math.floor(z)))[2]

    def clear(x, z, strict):
        info = info_at(x, z)
        return not info or info.get("road") is None and (info.get("site") is None or not strict and info.get("site_k", 1.0) >= 0.6)

    def dry(big=0):
        for _ in range(12):
            lx, lz = rng.randint(2, 13), rng.randint(2, 13)
            if water_lv[lx][lz] is not None or not clear(x0 + lx, z0 + lz, False):
                continue
            y = surf_y[lx][lz] + 1
            if all(ch.get(lx, y + k, lz) in T2.OPEN3 or k == 0 and B.IS_KIT[ch.get(lx, y, lz)] and not B.SOLID[ch.get(lx, y, lz)] for k in range(2 + big)):
                return lx, y, lz
        return None

    def shore():
        for _ in range(24):
            at = dry()
            if at is None:
                return None
            if any(0 <= at[0] + dx < CS and 0 <= at[2] + dz < CS and water_lv[at[0] + dx][at[2] + dz] is not None for dx in (-3, -1, 0, 1, 3) for dz in (-3, -1, 0, 1, 3)):
                return at
        return None

    def put(sp, at):
        d = FA.get(sp)
        lx, y, lz = at
        strict = d["fight"] in ("hostile", "territorial")
        if not clear(x0 + lx + 0.5, z0 + lz + 0.5, strict):
            return
        n = rng.randint(*FA.group_range(sp))
        spread = 1.5 + n * 0.3 + d["w"] * 2.0
        for _ in range(n):
            px, pz = x0 + lx + rng.uniform(-spread, spread) + 0.5, z0 + lz + rng.uniform(-spread, spread) + 0.5
            if not clear(px, pz, strict):
                px, pz = x0 + lx + 0.5, z0 + lz + 0.5
            ch.spawns.append({"type": "creature", "species": sp, "x": px, "y": y, "z": pz, "group": gkey})

    def pick(bname, but=None):
        lst = [(s, w) for s, w in FAUNA4.get(bname, ()) if s != but and not FA.lives_in_water(s)]
        return T2._choose(rng, lst) if lst else None

    def settle(sp):
        d = FA.get(sp)
        return (shore() if d["move"] == "amphibious" else None) or (None if sp in ("seal", "sea_turtle", "otter", "duck") else dry(2 if d["h"] > 2.4 else 1 if d["h"] > 1.7 else 0))
    first = None
    at = dry()
    if at is not None and rng.random() < 0.3:
        first = pick(biome_n[at[0]][at[2]])
        if first is not None:
            q = settle(first)
            if q is not None:
                put(first, q)
            if rng.random() < 0.35:
                other = pick(biome_n[at[0]][at[2]], but=first)
                q = settle(other) if other else None
                if q is not None:
                    put(other, q)
    if rng.random() < 0.3:
        for _ in range(10):
            lx, lz = rng.randint(2, 13), rng.randint(2, 13)
            wl, info = water_lv[lx][lz], cols[(lx, lz)][2]
            if wl is None or wl - surf_y[lx][lz] < 2 or info and info.get("site") is not None or ch.get(lx, wl, lz) != WATER_B:
                continue
            d = wl - surf_y[lx][lz]
            lst = [(s, w) for s, w in FAUNA4.get(biome_n[lx][lz], ()) if FA.lives_in_water(s) and d >= DEEP.get(s, 2)] or [("fish", 1)]
            sp = T2._choose(rng, lst)
            put(sp, (lx, wl - (4 if DEEP.get(sp, 0) > 8 else 2 if sp in DEEP else 1), lz))
            break


# ================================================================================================ the titans
TITAN_CELL = 236                       # one to a square of this many blocks, where there is a place for it
TITAN_REACH = 34
TITANS = {"giant_taiga": "redwood", "taiga": "redwood", "snowy_taiga": "redwood", "forest": "oak", "autumn_forest": "oak", "plains": "oak", "meadow": "oak", "birch_forest": "oak", "highlands": "oak",
          "dark_forest": "oak", "jungle": "kapok", "swamp": "kapok", "bamboo_forest": "kapok", "savanna": "baobab", "cherry_grove": "cherry"}
TALL = {"redwood": 56, "oak": 32, "kapok": 46, "baobab": 24, "cherry": 26}      # (about how tall: what is seen of them over the others)
NAMES = {"redwood": "a tree as tall as a tower", "oak": "an oak as broad as a village", "kapok": "a great tree on walls of root", "baobab": "a baobab with a door in it", "cherry": "a cherry tree like a cloud"}


def titan_site(wm, seed, towns, gx, gz):
    """The titan of a wide cell of the map: (x, z, ground, kind) or None (kept with the map)."""
    memo = wm.__dict__.setdefault("_titans4", {})
    if (gx, gz) in memo:
        return memo[(gx, gz)]
    out = None
    rng = random.Random(hash64(seed, "titan4", gx, gz))
    if rng.random() < 0.8:
        for _ in range(26):
            x, z = int(gx * TITAN_CELL + rng.uniform(16, TITAN_CELL - 16)), int(gz * TITAN_CELL + rng.uniform(16, TITAN_CELL - 16))
            if not (70 < x < wm.size - 70 and 70 < z < wm.size - 70):
                continue
            h, biome, info = wm.column(x, z)
            kind = TITANS.get(BIOMES[biome])
            if kind is None or h < WATER + 3 or h > 122 or _busy(info):
                continue
            if any((t["x"] - x) ** 2 + (t["z"] - z) ** 2 < (t["r"] * 1.3 + 38) ** 2 for t in towns) or any((p["x"] - x) ** 2 + (p["z"] - z) ** 2 < 52 ** 2 for p in (getattr(wm, "pois", None) or ())):
                continue
            hs, ok = [h], True
            for k in range(12):
                an = k / 12.0 * math.tau
                for q in (4, 8, 13):
                    c = wm.column(int(x + math.cos(an) * q), int(z + math.sin(an) * q))
                    if _busy(c[2]):
                        ok = False
                    hs.append(c[0])
            if ok and max(hs) - min(hs) <= 5:
                out = (x, z, sorted(hs)[len(hs) // 2], kind)
                break
    memo[(gx, gz)] = out
    return out


def titan_cells(x, z, r):
    """The wide cells that have ground within r blocks of a place."""
    return [(gx, gz) for gx in range(int(x - r) // TITAN_CELL, int(x + r) // TITAN_CELL + 1) for gz in range(int(z - r) // TITAN_CELL, int(z + r) // TITAN_CELL + 1)]


def titans_near(wm, seed, towns, x, z, r):
    """The titans within r blocks: [(x, z, ground, kind)]."""
    out = []
    for gx, gz in titan_cells(x, z, r):
        s = titan_site(wm, seed, towns, gx, gz)
        if s is not None and (s[0] - x) ** 2 + (s[1] - z) ** 2 <= r * r:
            out.append(s)
    return out


class Titan(Dead):
    """One of them, as a set of blocks."""

    def leaves(self, x, y, z, r, leaf, ry=None, thin=0.12):
        """A mass of foliage: full outside, open within."""
        ry = ry or r * 0.72
        rng = self.rng
        for ix in range(int(x - r) - 1, int(x + r) + 2):
            for iz in range(int(z - r) - 1, int(z + r) + 2):
                for iy in range(int(y - ry) - 1, int(y + ry) + 2):
                    q = ((ix - x) / r) ** 2 + ((iy - y) / ry) ** 2 + ((iz - z) / r) ** 2
                    if q > 1.0 or q < 0.3 or q > 0.74 and rng.random() < 0.4 or rng.random() < thin:
                        continue
                    self.set(ix, iy, iz, leaf, 0, False)

    def limb(self, a, b_, r0, r1, log, sag=0.0, n=7):
        """A limb from a to b, thinning out, bowed by its own weight.  Returns its points."""
        pts = []
        for k in range(n + 1):
            t = k / float(n)
            pts.append((a[0] + (b_[0] - a[0]) * t, a[1] + (b_[1] - a[1]) * t - math.sin(t * math.pi) * sag, a[2] + (b_[2] - a[2]) * t))
        ax = 1 if abs(b_[0] - a[0]) >= abs(b_[2] - a[2]) else 2
        self._log = (log, ax)
        for k in range(n):
            p, q = pts[k], pts[k + 1]
            m = max(1, int(max(abs(q[i] - p[i]) for i in range(3)) * 1.5))
            for j in range(m + 1):
                t = j / float(m)
                c = [p[i] + (q[i] - p[i]) * t for i in range(3)]
                r = r0 + (r1 - r0) * (k + t) / n
                if r <= 0.8:
                    self.set(c[0], c[1], c[2], log, ax)
                else:
                    for ix in range(int(c[0] - r), int(c[0] + r) + 2):
                        for iy in range(int(c[1] - r), int(c[1] + r) + 2):
                            for iz in range(int(c[2] - r), int(c[2] + r) + 2):
                                if (ix + 0.5 - c[0] - 0.5) ** 2 + (iy - c[1]) ** 2 + (iz - c[2]) ** 2 <= r * r:
                                    self.set(ix, iy, iz, log, ax)
        return pts

    def trunk(self, top, radius, log, flute=(6, 0.09), hollow=None, door=None, y0=-4):
        """A trunk about the middle: radius(y); hollow: (inner radius, how high the room is); door: the way it faces (radians)."""
        ph = self.rng.random() * 6.28
        for y in range(y0, top + 1):
            R = radius(max(0, y))
            for dx in range(-int(R) - 2, int(R) + 3):
                for dz in range(-int(R) - 2, int(R) + 3):
                    d = math.hypot(dx, dz)
                    a = math.atan2(dz, dx)
                    if d > R * (1.0 + flute[1] * math.sin(a * flute[0] + ph)) + 0.35:
                        continue
                    if hollow and 1 <= y <= hollow[1]:
                        room = hollow[0] - (0.8 if y == hollow[1] else 0.0)
                        if d <= room:
                            self.set(self.x + dx, self.h + y, self.z + dz, AIR)
                            continue
                        if door is not None and y <= 3:
                            off = math.atan2(math.sin(a - door), math.cos(a - door))
                            if abs(off) * d < 1.25 and d > room - 1:
                                self.set(self.x + dx, self.h + y, self.z + dz, AIR)
                                continue
                    self.set(self.x + dx, self.h + y, self.z + dz, log, 0)

    def roots(self, n, reach, high, log, thick=1.0, fins=False):
        """Roots over the ground, or fins standing out from the trunk."""
        rng = self.rng
        a0 = rng.random() * 6.28
        for i in range(n):
            a = a0 + i * math.tau / n + rng.uniform(-0.18, 0.18)
            L = reach * rng.uniform(0.8, 1.15)
            for k in range(int(L * 2)):
                t = k / (L * 2.0)
                x, z = self.x + math.cos(a + math.sin(t * 5.0) * 0.12) * k * 0.5, self.z + math.sin(a + math.sin(t * 5.0) * 0.12) * k * 0.5
                g = self.g(x, z)
                up = high * (1.0 - t) ** (1.5 if fins else 2.2)
                for q in range(-2, int(self.h - g + up) + 1):
                    for w in ((0.0,) if thick <= 1.0 else (0.0, 0.7)):
                        self.set(x + math.cos(a + 1.57) * w, g + q, z + math.sin(a + 1.57) * w, log, 0, q <= 0 or fins)

    def vines(self, x, y, z, r, n, lo, hi):
        rng = self.rng
        for _ in range(n):
            a, d = rng.random() * 6.28, r * math.sqrt(rng.random())
            vx, vz = int(x + math.cos(a) * d), int(z + math.sin(a) * d)
            top = next((yy for yy in range(int(y + 2), int(y - 8), -1) if self.c.get((vx, yy, vz), (0,))[0] in LEAF), None)
            if top is None:
                continue
            while self.c.get((vx, top - 1, vz), (0,))[0] in LEAF:
                top -= 1
            for k in range(1, rng.randint(lo, hi)):
                if (vx, top - k, vz) in self.c or top - k < self.h + 2:
                    break
                self.set(vx, top - k, vz, VINE, 0, False)

    def den(self, r, door):
        """Somebody lived in the foot of it once."""
        rng, x, z, y = self.rng, self.x, self.z, self.h + 1
        at = lambda a, d: (x + int(round(math.cos(a) * d)), z + int(round(math.sin(a) * d)))                    # noqa: E731
        q = int(max(1.0, r - 0.8))
        things = [("trunk", 2.3), ("camp_seat", 1.2), ("fire_bowl_off", 3.4), ("sacks", 4.2), ("crate", -2.2)]
        rng.shuffle(things)
        for (k, off) in things[:3]:
            cx, cz = at(door + math.pi + (off - 2.6) * 0.55, q)
            if self.c.get((cx, y, cz), (AIR,))[0] == AIR and (cx, y, cz) in self.c:
                self.kit(k, cx, y, cz, rng.randrange(4))
        cx, cz = at(door + math.pi, max(0.0, q - 1.0))
        for yy in range(y + 1, y + 9):
            if self.c.get((cx, yy, cz), (0,))[0] in LOGS:
                self.set(cx, yy - 1, cz, KID["lantern_eave"], K.meta(0, K.variant("hearth", 1)))
                break

    def stair(self, radius, y1, wide=2, plank=None, a0=0.0):
        """Steps somebody nailed round it, half a block a pace, up to a deck at y1.  Returns the angle it ends at."""
        plank = plank or B.PLANKS["oak"]
        half = B.STEP_OF.get(plank)
        self.steps = {}                                    # where a step lies, and how high (in half blocks)
        n, a = 0, a0
        done, prev = {}, []
        while n <= y1 * 2:
            y = n / 2.0
            r = radius(int(y)) + 1.1
            cells = []
            for w in range(wide):
                c = (int(round(self.x + math.cos(a) * (r + w))), int(round(self.z + math.sin(a) * (r + w))))
                if c not in cells and not (c in done and done[c] > n - 14):
                    cells.append(c)
            if cells and prev and not any(abs(c[0] - p[0]) + abs(c[1] - p[1]) == 1 for c in cells for p in prev):
                # (only corner to corner with the step before: one more, between them, on the side away from the trunk)
                c, p = min(((c, p) for c in cells for p in prev), key=lambda q: abs(q[0][0] - q[1][0]) + abs(q[0][1] - q[1][1]))
                b = max(((c[0], p[1]), (p[0], c[1])), key=lambda q: (q[0] - self.x) ** 2 + (q[1] - self.z) ** 2)
                if b not in done or done[b] <= n - 14:
                    cells.append(b)
            for cx, cz in cells:
                done[(cx, cz)] = n
                self.steps[(cx, cz)] = n
                yy = self.h + n // 2
                if n & 1:
                    self.set(cx, yy + 1, cz, half or plank)
                    if not half:
                        self.set(cx, yy + 1, cz, plank)
                else:
                    self.set(cx, yy, cz, plank)
                for k in range(1 + (n & 1), 5 + (n & 1)):
                    self.set(cx, yy + k, cz, AIR)
            if cells:
                prev = cells
                n += 1
            a += 0.62 / r
        return a

    def deck(self, y, r_in, r_out, plank, gap):
        """A platform round the trunk with rails, open where the stair comes up."""
        well = set()
        for dx in range(-int(r_out) - 1, int(r_out) + 2):
            for dz in range(-int(r_out) - 1, int(r_out) + 2):
                d = math.hypot(dx, dz)
                if r_in - 0.5 < d <= r_out:
                    c = (self.x + dx, self.h + y, self.z + dz)
                    # (the stair comes up through it: nothing over the steps that lie less than a head under it)
                    n = getattr(self, "steps", {}).get((c[0], c[2]))
                    if n is not None and y - 3.6 < n / 2.0 < y:
                        well.add((dx, dz))
                        continue
                    if self.c.get(c, (0,))[0] not in LOGS:
                        self.set(*c, plank)
                    for k in range(1, 5):
                        q = (c[0], c[1] + k, c[2])
                        if self.c.get(q, (0,))[0] not in LOGS:
                            self.set(*q, AIR)
        for dx in range(-int(r_out) - 1, int(r_out) + 2):
            for dz in range(-int(r_out) - 1, int(r_out) + 2):
                if not r_in - 0.5 < math.hypot(dx, dz) <= r_out or (dx, dz) in well:
                    continue
                off = math.atan2(dz, dx) - gap
                if abs(math.atan2(math.sin(off), math.cos(off))) < 0.42:
                    continue
                for f, (ax, az) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))):
                    if math.hypot(dx + ax, dz + az) > r_out:
                        self.set(self.x + dx, self.h + y + 1, self.z + dz, KID["iron_rail"], K.meta((f + 2) & 3, K.MAT_ID["oak"]))
                        break


def _redwood(D):
    rng = D.rng
    log, leaf = B.LOG["redwood"], B.LEAVES["redwood"]
    top = min(rng.randint(50, 62), H - 12 - D.h)
    R0 = rng.uniform(4.0, 4.8)
    radius = lambda y: R0 * (1.0 - 0.72 * (y / float(top)) ** 1.15) + 3.0 * math.exp(-y / 2.6)                    # noqa: E731
    door = rng.random() * 6.28
    D.roots(9, 11, 2.6, log)
    D.trunk(top, radius, log, flute=(7, 0.08), hollow=(R0 - 0.9, 5), door=door)
    D.den(R0 - 0.9, door)
    y1 = 17 if top < 54 else 21
    a = D.stair(radius, y1, a0=door + 0.9)
    k0 = int(y1 + 5)
    n = 0
    y = float(k0)
    while y < top - 2:
        t = (y - k0) / float(top - k0)
        L = (10.5 * (1.0 - t) ** 0.8 + 2.4) * rng.uniform(0.85, 1.1)
        an = n * 2.399 + rng.uniform(-0.2, 0.2)
        r = radius(int(y))
        p0 = (D.x + math.cos(an) * r * 0.7, D.h + y, D.z + math.sin(an) * r * 0.7)
        p1 = (D.x + math.cos(an) * (r + L), D.h + y - L * 0.1 + 0.6, D.z + math.sin(an) * (r + L))
        pts = D.limb(p0, p1, 0.9 if L > 7 else 0.6, 0.5, log, sag=L * 0.06, n=5)
        for q in ((0.45, 0.8), (0.75, 1.0), (1.0, 0.78)) if L > 6 else ((0.85, 0.9),):
            c = pts[min(5, int(q[0] * 5))]
            D.leaves(c[0], c[1] + 0.4, c[2], max(2.0, L * 0.27 * q[1] + 0.9), leaf, max(1.3, L * 0.1 + 0.7))
        y += 0.8 + rng.random() * 0.6 + (1.0 - t) * 0.3
        n += 1
    for k in range(6):
        D.leaves(D.x, D.h + top + 3 - k * 1.8, D.z, 1.2 + k * 0.55, leaf, 1.4)
    D.deck(y1, radius(y1), radius(y1) + 4.4, B.PLANKS["oak"], a)
    da = a + math.pi
    r = radius(y1) + 3.2
    D.kit("telescope", int(round(D.x + math.cos(da) * r)), D.h + y1 + 1, int(round(D.z + math.sin(da) * r)), 0)
    D.kit("bench", int(round(D.x + math.cos(da + 0.9) * r)), D.h + y1 + 1, int(round(D.z + math.sin(da + 0.9) * r)), 0)


def _oak(D):
    rng = D.rng
    bn = BIOMES[D.ctx.wm.column(D.x, D.z)[1]]
    log = B.LOG["dark" if bn == "dark_forest" else "oak"]
    leaf = B.LEAVES[{"dark_forest": "dark", "autumn_forest": "autumn"}.get(bn, "oak")]
    top = rng.randint(11, 14)
    R0 = rng.uniform(3.4, 4.2)
    radius = lambda y: R0 * (1.0 - 0.18 * y / top) + 2.6 * math.exp(-y / 2.2)                    # noqa: E731
    D.roots(10, 12, 2.4, log, thick=2.0)
    D.trunk(top, radius, log, flute=(5, 0.12))
    n = rng.randint(7, 9)
    a0 = rng.random() * 6.28
    for i in range(n):
        an = a0 + i * math.tau / n + rng.uniform(-0.2, 0.2)
        L, up = rng.uniform(14.0, 20.0), rng.uniform(5.0, 13.0)
        p0 = (D.x + math.cos(an) * 1.5, D.h + top - 3 + rng.uniform(-2, 1), D.z + math.sin(an) * 1.5)
        p1 = (D.x + math.cos(an) * L, D.h + top + up, D.z + math.sin(an) * L)
        pts = D.limb(p0, p1, 1.9, 0.7, log, sag=-L * 0.05 if i % 2 else L * 0.12, n=8)
        for k in (4, 6, 8):
            c = pts[k]
            D.leaves(c[0], c[1] + 1.2, c[2], rng.uniform(4.4, 6.0) * (0.8 + k * 0.03), leaf, rng.uniform(2.6, 3.6))
        for s in (-1, 1):
            c = pts[5]
            q = (c[0] + math.cos(an + s * 0.9) * 7.0, c[1] + rng.uniform(1.0, 4.0), c[2] + math.sin(an + s * 0.9) * 7.0)
            D.limb(c, q, 0.9, 0.5, log, n=4)
            D.leaves(q[0], q[1] + 0.6, q[2], rng.uniform(3.8, 5.0), leaf, rng.uniform(2.2, 3.0))
    q = D.limb((D.x, D.h + top - 1, D.z), (D.x + rng.uniform(-3, 3), D.h + top + 15, D.z + rng.uniform(-3, 3)), 2.2, 0.8, log, n=6)[-1]
    D.leaves(q[0], q[1], q[2], 7.5, leaf, 4.6)
    D.leaves(D.x, D.h + top + 9, D.z, 9.0, leaf, 4.0)
    D.vines(D.x, D.h + top + 6, D.z, 17, 26, 3, 8)


def _kapok(D):
    rng = D.rng
    log, leaf = B.LOG["jungle"], B.LEAVES["jungle"]
    top = min(rng.randint(42, 52), H - 14 - D.h)
    radius = lambda y: 2.9 - 1.0 * y / float(top)                    # noqa: E731
    D.trunk(top, radius, log, flute=(6, 0.05))
    D.roots(8, 10, 13.0, log, fins=True)
    a0 = rng.random() * 6.28
    for ring, (y, L, n, r) in enumerate(((top - 9, 15.0, 7, 6.0), (top - 4, 10.0, 6, 6.2), (top, 5.0, 4, 5.6))):
        for i in range(n):
            an = a0 + ring * 0.5 + i * math.tau / n
            l_ = L * rng.uniform(0.85, 1.12)
            p1 = (D.x + math.cos(an) * l_, D.h + y + l_ * 0.35, D.z + math.sin(an) * l_)
            pts = D.limb((D.x, D.h + y, D.z), p1, 1.3, 0.6, log, sag=-1.0, n=6)
            D.leaves(p1[0], p1[1] + 1.0, p1[2], r * rng.uniform(0.9, 1.1), leaf, r * 0.4)
            D.leaves(pts[4][0], pts[4][1] + 1.4, pts[4][2], r * 0.72, leaf, r * 0.34)
    D.leaves(D.x, D.h + top + 5, D.z, 7.5, leaf, 3.2)
    D.vines(D.x, D.h + top - 2, D.z, 16, 60, 6, 22)
    # a line of lianas down the trunk itself: a way up, for whoever dares
    a = rng.randrange(4)
    dx, dz = ((0, -1), (1, 0), (0, 1), (-1, 0))[a]
    for y in range(1, top - 9):
        for r in (3, 4, 2):
            c = (D.x + dx * r, D.h + y, D.z + dz * r)
            if D.c.get(c, (0,))[0] in LOGS:
                break
            if D.c.get((c[0] - dx, c[1], c[2] - dz), (0,))[0] in LOGS:
                D.set(*c, LADDER, a)
                break


def _baobab(D):
    rng = D.rng
    log, leaf = B.LOG["acacia"], B.LEAVES["acacia"]
    top = rng.randint(15, 19)
    R0 = rng.uniform(5.4, 6.4)
    radius = lambda y: R0 * (1.0 - 0.42 * max(0.0, (y - top * 0.45) / (top * 0.55)) ** 1.4) + 1.2 * math.exp(-y / 1.6)                    # noqa: E731
    door = rng.random() * 6.28
    D.trunk(top, radius, log, flute=(9, 0.05), hollow=(R0 - 1.7, 5), door=door)
    D.roots(8, 5, 1.4, log)
    D.den(R0 - 1.7, door)
    a0 = rng.random() * 6.28
    for i in range(9):
        an = a0 + i * math.tau / 9 + rng.uniform(-0.2, 0.2)
        L, up = rng.uniform(7.0, 12.0), rng.uniform(4.0, 9.0)
        p1 = (D.x + math.cos(an) * L, D.h + top + up, D.z + math.sin(an) * L)
        pts = D.limb((D.x + math.cos(an) * 2.4, D.h + top - 1, D.z + math.sin(an) * 2.4), p1, 1.6, 0.6, log, sag=-1.4, n=6)
        for s in (-0.6, 0.6):
            q = (pts[4][0] + math.cos(an + s) * 4.4, pts[4][1] + rng.uniform(2.0, 4.0), pts[4][2] + math.sin(an + s) * 4.4)
            D.limb(pts[4], q, 0.7, 0.5, log, n=3)
            D.leaves(q[0], q[1] + 0.8, q[2], rng.uniform(2.6, 3.6), leaf, 1.3)
        D.leaves(p1[0], p1[1] + 0.8, p1[2], rng.uniform(3.0, 4.0), leaf, 1.4)


def _cherry(D):
    rng = D.rng
    log, leaf = B.LOG["cherry"], B.LEAVES["blossom"]
    top = rng.randint(9, 12)
    radius = lambda y: 2.7 - 0.7 * y / top + 2.0 * math.exp(-y / 1.8)                    # noqa: E731
    D.roots(8, 8, 1.8, log)
    D.trunk(top, radius, log, flute=(4, 0.16))
    a0 = rng.random() * 6.28
    for i in range(8):
        an = a0 + i * math.tau / 8 + rng.uniform(-0.25, 0.25)
        L, up = rng.uniform(11.0, 17.0), rng.uniform(4.0, 10.0)
        p1 = (D.x + math.cos(an) * L, D.h + top + up - L * 0.12, D.z + math.sin(an) * L)
        pts = D.limb((D.x, D.h + top - 2, D.z), p1, 1.4, 0.5, log, sag=-L * 0.16, n=8)
        for k in (4, 6, 8):
            D.leaves(pts[k][0], pts[k][1] + 0.8, pts[k][2], rng.uniform(3.8, 5.4), leaf, rng.uniform(1.9, 2.6), thin=0.2)
        for k in range(5):                                       # (boughs that hang)
            a2, d2 = rng.random() * 6.28, rng.uniform(1.0, 4.0)
            cx, cz = p1[0] + math.cos(a2) * d2, p1[2] + math.sin(a2) * d2
            for q in range(rng.randint(2, 6)):
                D.set(cx, p1[1] - 1 - q, cz, leaf, 0, False)
    D.leaves(D.x, D.h + top + 8, D.z, 8.0, leaf, 3.4, thin=0.2)
    for _ in range(3):
        a, d = rng.random() * 6.28, rng.uniform(4.0, 6.5)
        cx, cz = int(D.x + math.cos(a) * d), int(D.z + math.sin(a) * d)
        if D.g(cx, cz) == D.h:
            D.kit("bench", cx, D.h + 1, cz, rng.randrange(4))


MAKE = {"redwood": _redwood, "oak": _oak, "kapok": _kapok, "baobab": _baobab, "cherry": _cherry}


def titan(ctx, gx, gz):
    """The blocks of a cell's titan by chunk, and its tiles (cached)."""
    memo = ctx.__dict__.setdefault("titans4", OrderedDict())
    v = memo.get((gx, gz))
    if v is None:
        s = titan_site(ctx.wm, ctx.seed, ctx.towns, gx, gz)
        if s is None:
            v = ({}, {})
        else:
            D = Titan(ctx, s[0], s[1], s[2], random.Random(hash64(ctx.seed, "titan4-make", gx, gz)))
            MAKE[s[3]](D)
            v = D.by_chunk()
        memo[(gx, gz)] = v
        if len(memo) > 12:
            memo.popitem(last=False)
    else:
        memo.move_to_end((gx, gz))
    return v


def titans(ctx, ch, x0, z0, surf_y):
    """What of a titan stands in this chunk; the lesser trees give it room."""
    cx, cz = x0 >> 4, z0 >> 4
    for gx in range((x0 - TITAN_REACH) // TITAN_CELL, (x0 + CS + TITAN_REACH) // TITAN_CELL + 1):
        for gz in range((z0 - TITAN_REACH) // TITAN_CELL, (z0 + CS + TITAN_REACH) // TITAN_CELL + 1):
            s = titan_site(ctx.wm, ctx.seed, ctx.towns, gx, gz)
            if s is None or s[0] + TITAN_REACH < x0 or s[0] - TITAN_REACH > x0 + CS or s[1] + TITAN_REACH < z0 or s[1] - TITAN_REACH > z0 + CS:
                continue
            blocks, tiles = titan(ctx, gx, gz)
            clear = 17 if s[3] in ("oak", "cherry") else 13
            for lx in range(CS):
                for lz in range(CS):
                    if (x0 + lx - s[0]) ** 2 + (z0 + lz - s[1]) ** 2 > clear * clear:
                        continue
                    for y in range(surf_y[lx][lz] + 1, min(H - 2, surf_y[lx][lz] + 44)):
                        v = ch.get(lx, y, lz)
                        if v in LOGS or v in LEAF or v == VINE:
                            ch.set(lx, y, lz, AIR)
            for (lx, y, lz, bid, meta) in blocks.get((cx, cz), ()):
                cur = ch.get(lx, y, lz)
                if bid in LEAF or bid == VINE:
                    if cur not in SOFT and cur not in LEAF:
                        continue
                elif bid == AIR and y <= surf_y[lx][lz]:
                    continue
                ch.set(lx, y, lz, bid, meta)
            for (lx, y, lz, tile) in tiles.get((cx, cz), ()):
                ch.set_tile(lx, y, lz, dict(tile))
