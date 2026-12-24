"""Generation 3: the living world of the chunks - trees, ground features, cave life and wildlife (no server needed).

    python tests/test_world_g3.py [seed] [size]          (default 1234 2048; about a minute)

  * a world made with create_world's default version is generation 3 and its chunks take the generation-3 branches of
    terrain2 (ctx.g3); a generation-2 world's do not (tests/golden_v2.py proves those unchanged);
  * the builders (sentient/world/flora.py): every generation-3 tree and ground feature, built thousands of times on flat
    and on uneven ground, is joined face to face to the ground, and stays within the reach terrain2 counts on;
  * the chunks hold the new trees and features where they belong: old-growth giants on 2x2 trunks in the forests, the
    dark forests and the giant taiga, weeping willows by the water, birch groves, cherry blossom in the meadows, autumn
    maples in red, orange and gold, palm clusters on tropical beaches, acacias and baobabs in the savanna, bamboo groves,
    dead snags in the wasteland, mossy boulders and boulder fields, fallen logs with moss and mushrooms, outcrops of rock
    on the hills, flower meadows in patches of colour, berry bushes, ferns and leaf litter under the trees, reeds,
    cattails and lily pads at the water, pebble beaches, glow lichen and mushrooms in the caves, snowy spruces;
  * grounded: in 3x3 blocks of wild chunks every log, leaf and rock of a tree or feature is joined to the ground through
    the structure (no floating leaves), every plant and carpet stands on something solid, every vine and lichen hangs on
    something;
  * nothing of the flora on a town's streets and plots (its plan_town plan; the town itself left unstamped to see the
    ground beneath), on a road, in the water (lily pads on it are all), in a cave mouth, at a site of the lost age or a
    wild structure (left unstamped too), or in the canyon country's arches and hoodoos;
  * a tropical world's bamboo groves (stems with leaf tufts), swamps (weeping willows, swamp oaks hung with vines),
    palm clusters and jungle vines, grounded like the rest;
  * the same seed gives the same chunks, from a fresh context and in any order;
  * the wildlife: only species of the catalogue, spawn records exactly as generation 2 writes them, every biome stocked,
    land animals on open ground and fish in the water;
  * people's eyes (ai/landscape.scan_blocks) still work over the new land;
  * how long a chunk takes to generate (reported, and held to a sane bound).
"""
import collections
import math
import os
import random
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


from sentient.world import blocks as B                  # noqa: E402
from sentient.world import fauna as FA                  # noqa: E402
from sentient.world import flora as F                   # noqa: E402
from sentient.world import gen as G                     # noqa: E402
from sentient.world import terrain2 as T2               # noqa: E402
from sentient.world.chunk import CS, H                  # noqa: E402
from sentient.world.worldmap import BIOMES, WATER       # noqa: E402

b = B.bid
LOGS = set(B.LOG.values())
LEAVES = set(B.LEAVES.values())
VINE, BAMBOO, LICHEN, LILY = b("vine"), b("bamboo"), b("glow_lichen"), b("lily_pad")
WATER_B, ICE, LAVA, SNOW_L = b("water"), b("ice"), b("lava"), b("snow_layer")
CARPETS = {b("leaf_litter"), b("moss_carpet"), b("pebbles"), SNOW_L}
STACKS = {b("sugarcane"), b("cactus")}
GRASS_TIP, TALL_GRASS = b("grass_tip"), b("tall_grass")
FLORA_IDS = LOGS | LEAVES | {VINE, BAMBOO}
N6 = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


# ================================================================================================ the builders
def _simulate(blocks, ground, rocky=False):
    """terrain2._put on a patch of ground (ground(x, z) = height of the top ground cell, relative to the base)."""
    occ = {}
    for (x, y, z, blk, m) in blocks:
        cur = occ.get((x, y, z))
        inground = y <= ground(x, z)
        if blk in LOGS:
            ok = (not inground and (cur is None or cur in LEAVES)) or (rocky and inground)
        elif blk in LEAVES or blk == VINE:
            ok = not inground and cur is None
        elif rocky:
            ok = cur is None or cur in LEAVES
        else:
            ok = not inground and cur is None
        if ok:
            occ[(x, y, z)] = blk
    return occ


def _floating(occ, ground):
    seen = set()
    q = collections.deque()
    for (x, y, z) in occ:
        if y - 1 <= ground(x, z) or any(y <= ground(x + dx, z + dz) for dx, dz in F.N4):
            seen.add((x, y, z))
            q.append((x, y, z))
    while q:
        x, y, z = q.popleft()
        for dx, dy, dz in N6:
            n = (x + dx, y + dy, z + dz)
            if n in occ and n not in seen:
                seen.add(n)
                q.append(n)
    return [c for c in occ if c not in seen]


def _ground(seed, spread):
    """Flat ground (spread 0) or uneven ground: the columns round the root within a block of it, farther ones within
    `spread` (terrain2 grows no tree where a neighbour is more than two blocks off)."""
    r = random.Random(seed)
    cache = {}

    def g(x, z):
        k = (x, z)
        if k not in cache:
            if k == (0, 0) or not spread:
                cache[k] = -1
            elif abs(x) <= 1 and abs(z) <= 1:
                cache[k] = -1 + r.randint(-1, 1)
            else:
                cache[k] = -1 + r.randint(-spread, spread)
        return cache[k]
    return g


def builder_checks(n=160):
    t0 = time.time()
    bad, reach_bad, built = collections.Counter(), [], 0
    for kind in F.REACH3:
        for i in range(n):
            s = (0.65, 0.85, 1.0, 1.1, 1.2)[i % 5]
            blocks = F.tree3(kind, random.Random(i * 7919 + 13), s, max_t=40, lean=(1, 0) if i % 2 else None)
            built += 1
            for spread in (0, 2):
                g = _ground(i * 31 + spread, spread)
                if _floating(_simulate(blocks, g), g):
                    bad[kind] += 1
            occ = _simulate(blocks, _ground(0, 0))
            reach = max(max(abs(x), abs(z)) for (x, y, z) in occ)
            low = max([max(abs(x), abs(z)) for (x, y, z) in occ if y <= 1] or [0])
            if reach > F.REACH3[kind][0] or low > F.REACH3[kind][1]:
                reach_bad.append((kind, reach, low))
    rocks = [b("stone"), b("cobblestone"), b("granite")]
    feats = {
        "boulder3": lambda r: F.boulder3(r, rocks, b("mossy_cobblestone"), b("moss_carpet"), size=r.uniform(0.6, 1.2)),
        "bamboo3": lambda r: (F.bamboo3(r), []),
        "bush3": lambda r: (F.bush3(r, B.LEAVES["oak"], B.LOG["oak"]), []),
        "rock_columns": lambda r: (F.rock_columns(r, rocks, taper=r.random() < 0.5), []),
        "termite_mound": lambda r: (F.termite_mound(r, b("coarse_dirt"), b("terracotta")), []),
        "fallen_log3": lambda r: F.fallen_log3(r, B.LOG["oak"], r.randint(3, 6), r.random() < 0.5, moss=b("moss_carpet"),
                                               mush=(b("mushroom_brown"),))[:2],
        "stump3": lambda r: F.stump3(r, B.LOG["oak"], b("moss_carpet"), (b("mushroom_red"),))[:2],
    }
    fbad = collections.Counter()
    for name, fn in feats.items():
        for i in range(n):
            solid, soft = fn(random.Random(i))
            for spread in ((0, 1) if name in ("fallen_log3", "stump3") else (0, 2)):
                g = _ground(i, spread) if name not in ("fallen_log3", "stump3") else _ground(i, 0)
                occ = _simulate(solid, g, rocky=name in ("boulder3", "rock_columns", "termite_mound"))
                if _floating(occ, g):
                    fbad[name] += 1
                for (x, y, z, blk, m) in soft:            # carpets and plants: on the feature or on the ground
                    if (x, y - 1, z) not in occ and y - 1 != g(x, z):
                        fbad[name] += 1
    check(not bad and built == len(F.REACH3) * n, "every generation-3 tree is joined to the ground face to face, on flat and uneven "
          "ground (%d kinds, %d trees, %s)" % (len(F.REACH3), built * 3, dict(bad) or "none floating"))
    check(not reach_bad, "and stays within the reach terrain2 reckons with (%s)" % (reach_bad[:4] or "all within"))
    check(not fbad, "ground features (boulders, bamboo, bushes, rock columns, termite mounds, fallen logs, stumps) are joined to "
          "the ground, their moss and mushrooms on something solid (%s; %.1fs)" % (dict(fbad) or "all", time.time() - t0))


# ================================================================================================ chunks
class Area:
    """A 3x3 block of generated chunks around (cx, cz), with world-coordinate access."""

    def __init__(self, ctx, cx, cz, gen=None):
        self.ctx, self.cx, self.cz = ctx, cx, cz
        gen = gen or (lambda a, c: G.generate(ctx, a, c))
        self.chunks = {(cx + i, cz + j): gen(cx + i, cz + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}
        self.cols = {}

    def col(self, x, z):
        c = self.cols.get((x, z))
        if c is None:
            c = self.cols[(x, z)] = self.ctx.wm.column(x, z)
        return c

    def get(self, x, y, z):
        ch = self.chunks.get((x >> 4, z >> 4))
        if ch is None or y < 0 or y >= H:
            return None
        return ch.ids[(((x & 15) << 4) | (z & 15)) * H + y]

    def meta(self, x, y, z):
        ch = self.chunks.get((x >> 4, z >> 4))
        return ch.meta[(((x & 15) << 4) | (z & 15)) * H + y] if ch is not None and 0 <= y < H else 0

    def centre(self):
        x0, z0 = self.cx * CS, self.cz * CS
        for x in range(x0, x0 + CS):
            for z in range(z0, z0 + CS):
                yield x, z


def grounding(area):
    """Problems in the centre chunk: (feature blocks not joined to the ground, plants/carpets/vines with nothing under or
    beside them)."""
    X0, Z0 = (area.cx - 1) * CS, (area.cz - 1) * CS
    feat = set()
    for x in range(X0, X0 + 3 * CS):
        for z in range(Z0, Z0 + 3 * CS):
            h = area.col(x, z)[0]
            ch = area.chunks[(x >> 4, z >> 4)]
            base = (((x & 15) << 4) | (z & 15)) * H
            ids = ch.ids
            for y in range(1, H - 1):
                v = ids[base + y]
                if not v:
                    continue
                if v in FLORA_IDS:
                    if v != VINE:
                        feat.add((x, y, z))
                elif y > h and B.SOLID[v] and v not in CARPETS and v not in (WATER_B, ICE, LAVA) and B.SHAPE[v] == "cube":
                    feat.add((x, y, z))
    seen = set()
    q = collections.deque()
    for c in feat:
        x, y, z = c
        for dx, dy, dz in N6:
            n = (x + dx, y + dy, z + dz)
            if n in feat:
                continue
            v = area.get(*n)
            if v and B.SOLID[v] and v not in CARPETS and v not in (WATER_B, ICE, LAVA) and n[1] <= area.col(n[0], n[2])[0]:
                seen.add(c)
                q.append(c)
                break
    while q:
        x, y, z = q.popleft()
        for dx, dy, dz in N6:
            n = (x + dx, y + dy, z + dz)
            if n in feat and n not in seen:
                seen.add(n)
                q.append(n)
    x0, z0 = area.cx * CS, area.cz * CS
    floating = sorted(c for c in feat if c not in seen and x0 <= c[0] < x0 + CS and z0 <= c[2] < z0 + CS)
    loose = []
    for (x, z) in area.centre():
        for y in range(2, H - 1):
            v = area.get(x, y, z)
            if not v:
                continue
            below = area.get(x, y - 1, z)
            sh = B.SHAPE[v]
            if v == LILY:
                ok = below == WATER_B
            elif v == VINE:
                ok = area.get(x, y + 1, z) in FLORA_IDS or any(B.SOLID[area.get(x + dx, y, z + dz) or 0] for dx, dz in B.DIRS)
            elif v == LICHEN:
                dx, dz = B.DIRS[(area.meta(x, y, z) + 2) & 3]
                ok = bool(B.SOLID[area.get(x + dx, y, z + dz) or 0])
            elif v == GRASS_TIP:
                ok = below == TALL_GRASS
            elif v in STACKS:
                ok = below in STACKS or bool(below and B.SOLID[below])
            elif sh in ("cross", "carpet", "layer"):
                ok = bool(below and B.SOLID[below] and below not in CARPETS)
            else:
                continue
            if not ok:
                loose.append((B.BLOCKS[v]["name"], x, y, z))
    return floating, loose


def wild_chunks(ctx, step=2):
    """Chunks whose 3x3 block holds no town building, bridge, site of the lost age or wild structure (nothing above the
    ground but what grows there), by the biome of their middle."""
    wm = ctx.wm
    out = collections.defaultdict(list)
    n = wm.size // CS
    for cx in range(3, n - 3, step):
        for cz in range(3, n - 3, step):
            x, z = cx * CS + 8, cz * CS + 8
            h, bi, info = wm.column(x, z)
            if info and (info.get("site") is not None or info.get("road") is not None):
                continue
            if any((t["x"] - x) ** 2 + (t["z"] - z) ** 2 < (t["r"] * 1.12 + 40) ** 2 for t in ctx.town_near(x, z)):
                continue
            if any(abs(wx - x) < wr + 28 and abs(wz - z) < wr + 28 for (wx, wz, wr) in T2._works3(ctx, x - 60, z - 60, x + 60, z + 60)):
                continue
            if T2._blocked3(ctx, x, z, 0, 28, []):
                continue                                   # (a road, and maybe a bridge, near)
            out[BIOMES[bi]].append((cx, cz))
    return out


def shore_chunks(ctx, k=40):
    """Chunks along rivers and lakes, away from towns."""
    wm = ctx.wm
    seen = []
    for r in wm.rivers:
        for (px, pz) in r["pts"][::5]:
            cx, cz = int(px) >> 4, int(pz) >> 4
            if (cx, cz) in seen or not (2 < cx < wm.size // CS - 3 and 2 < cz < wm.size // CS - 3):
                continue
            x, z = cx * CS + 8, cz * CS + 8
            if any((t["x"] - x) ** 2 + (t["z"] - z) ** 2 < (t["r"] * 1.12 + 24) ** 2 for t in ctx.town_near(x, z)):
                continue
            if BIOMES[wm.column(x + 12, z)[1]] in ("ocean", "deep_ocean", "beach"):
                continue
            seen.append((cx, cz))
    random.Random(5).shuffle(seen)
    return seen[:k]


def count(chs, ids):
    ids = set(ids)
    return sum(1 for ch in chs for v in ch.ids if v in ids)


def world_checks(seed, size):
    from sentient.world.genesis import create_world
    t0 = time.time()
    wm, hist, _ = create_world(seed, size, version=3)
    feats = wm.to_features()
    ctx = G.make_context(seed, feats, hist.towns)
    print("world %d (%d blocks, generation %s) in %.1fs: %d towns" % (seed, size, feats.get("worldgen", 2), time.time() - t0, len(hist.towns)))
    check(ctx.g3 and feats.get("worldgen") == 3, "a new world is generation 3 and its chunks grow generation-3 flora (ctx.g3)")
    wm2, hist2, _ = create_world(seed, size, version=2)
    check(not G.make_context(seed, wm2.to_features(), hist2.towns).g3, "a generation-2 world's chunks take none of it")

    by = wild_chunks(ctx)
    print("     wild chunks by biome: %s" % ", ".join("%s %d" % (k, len(v)) for k, v in sorted(by.items())))
    rnd = random.Random(seed)
    gen_times = []
    cache = {}

    def gen(cx, cz):
        ch = cache.get((cx, cz))
        if ch is None:
            t = time.perf_counter()
            ch = cache[(cx, cz)] = G.generate(ctx, cx, cz)
            gen_times.append(time.perf_counter() - t)
        return ch

    def sample(biome, k=4):
        cells = by.get(biome) or []
        return rnd.sample(cells, min(k, len(cells)))

    # ---- the new trees and features, where they belong -------------------------------------------------------------
    giants = collections.defaultdict(list)
    for gx in range(size // T2.GIANT_CELL):
        for gz in range(size // T2.GIANT_CELL):
            g = T2._giant3(ctx, gx, gz)
            if g:
                giants[g[3]].append(g)
    print("     landmark giants: %s" % ", ".join("%s %d" % (k, len(v)) for k, v in sorted(giants.items())))
    trunk_ok = collections.Counter()
    for kind, lst in giants.items():
        for (gx, gz, gh, _k, _s, _sd) in lst[:3]:
            ch = gen(gx >> 4, gz >> 4)
            area = {}
            for dx in (0, 1):
                for dz in (0, 1):
                    x, z = gx + dx, gz + dz
                    c = gen(x >> 4, z >> 4)
                    area[(dx, dz)] = all(c.ids[(((x & 15) << 4) | (z & 15)) * H + y] in LOGS for y in range(gh + 3, gh + 7))
            if all(area.values()):
                trunk_ok[kind] += 1
    check(len(giants) >= 3 and sum(trunk_ok.values()) >= 3 and all(trunk_ok[k] for k in giants),
          "old-growth giants stand on 2x2 trunks (%s)" % dict(trunk_ok))
    check(any(k in giants for k in ("giant_oak", "giant_dark")) and any(k in giants for k in ("giant_spruce", "redwood3")),
          "in the forests or dark forests, and in the taiga")

    def biome_chunks(biome, k=4):
        return [gen(cx, cz) for (cx, cz) in sample(biome, k)]

    forest = biome_chunks("forest", 5)
    if forest:
        birch = count(forest, [B.LOG["birch"]])
        litter = fern = shade = 0
        open_litter = opens = 0
        for ch in forest:
            for lx in range(CS):
                for lz in range(CS):
                    c = (lx << 4) | lz
                    base = c * H
                    top = ch.heightmap[c]
                    hgt = ctx.wm.column(ch.cx * CS + lx, ch.cz * CS + lz)[0]
                    above = ch.ids[base + hgt + 1]
                    under = top > hgt + 3 and ch.ids[base + top] in LEAVES
                    if under:
                        shade += 1
                        litter += above == b("leaf_litter")
                        fern += above == b("fern")
                    else:
                        opens += 1
                        open_litter += above in (b("leaf_litter"), b("fern"))
        check(shade and (litter + fern) / shade > 2.0 * open_litter / max(1, opens),
              "ferns and leaf litter grow under the trees (%d of %d shaded columns, %d of %d open ones)"
              % (litter + fern, shade, open_litter, opens))
        check(birch > 0 and count(forest, [b("berry_bush")]) + count(biome_chunks("taiga", 4), [b("berry_bush")]) > 0,
              "forests have their birches and berry bushes (%d birch logs)" % birch)
    # birch groves (and cherry groves in the meadows): chunks whose middle lies in a grove
    for biome, log, what in (("forest", B.LOG["birch"], "birch groves in the forests"), ("meadow", B.LOG["cherry"], "cherry groves in the meadows"),
                             ("plains", B.LOG["oak"], "copses on the plains")):
        cells = [c for c in by.get(biome, []) if ctx.n_grove.noise2((c[0] * CS + 8) / 40.0, (c[1] * CS + 8) / 40.0) > T2.GROVE3_T[biome] + 0.05]
        chs = [gen(*c) for c in cells[:3]]
        if chs:
            n_log = count(chs, [log])
            other = count(chs, LOGS - {log})
            check(n_log > 30 and n_log > other * (1.0 if biome != "plains" else 0.3), "%s (%d logs of theirs, %d others in %d chunks)"
                  % (what, n_log, other, len(chs)))
        else:
            print("     (no %s chunk in a grove in this world)" % biome)
    autumn = biome_chunks("autumn_forest", 4)
    if autumn:
        cols_ = {k: count(autumn, [B.LEAVES[k]]) for k in ("maple", "autumn", "golden")}
        check(all(v > 20 for v in cols_.values()), "autumn maples in red, orange and gold (%s)" % cols_)
    dark = biome_chunks("dark_forest", 3)
    if dark:
        check(count(dark, [B.LOG["dark"]]) > 100 and count(dark, [b("moss_carpet")]) > 20,
              "dark forests: dark oaks, a floor of moss (%d moss)" % count(dark, [b("moss_carpet")]))
    savanna = biome_chunks("savanna", 6)
    if savanna:
        check(count(savanna, [B.LOG["acacia"]]) > 0 and ("baobab" in giants), "acacias in the savanna, and baobabs (%d)" % len(giants.get("baobab", [])))
    waste = biome_chunks("wasteland", 5)
    if waste:
        wid = BIOMES.index("wasteland")
        dead = other = 0
        for ch in waste:
            for i, v in enumerate(ch.ids):
                if v in LOGS and ch.biomes[i // H] == wid:
                    dead += v == B.LOG["dead"]
                    other += v != B.LOG["dead"]
        check(dead > 0 and dead > 3 * other, "dead snags in the wasteland (%d dead logs in its columns, %d others reaching in from the "
              "lands around)" % (dead, other))
    snowy = biome_chunks("snowy_taiga", 4) or biome_chunks("tundra", 4)
    if snowy:
        snow_on_spruce = 0
        for ch in snowy:
            for i in range(0, len(ch.ids) - 1):
                if ch.ids[i] == B.LEAVES["spruce"] and ch.ids[i + 1] == SNOW_L:
                    snow_on_spruce += 1
        check(snow_on_spruce > 20, "snow lies on the spruces of the cold lands (%d tiers)" % snow_on_spruce)
    # flower meadows, in patches of colour
    meadow = biome_chunks("meadow", 5) + biome_chunks("alpine_meadow", 3)
    if meadow:
        fl = [(ch.cx * CS + (i // H >> 4), i % H, ch.cz * CS + ((i // H) & 15), ch.meta[i]) for ch in meadow for i, v in enumerate(ch.ids) if v == b("flower")]
        pos = {(x, z) for (x, y, z, m) in fl}
        clustered = sum(1 for (x, y, z, m) in fl if sum((x + dx, z + dz) in pos for dx in (-2, -1, 0, 1, 2) for dz in (-2, -1, 0, 1, 2)) >= 3)
        hues = collections.Counter(m // 6 for (x, y, z, m) in fl)
        check(len(fl) > 60 and clustered > 0.6 * len(fl) and len(hues) >= 3,
              "flower meadows in patches (%d flowers, %d%% with others round them) of several colours (%d hue groups)"
              % (len(fl), 100 * clustered // max(1, len(fl)), len(hues)))
    # rocks: boulders, mossy ones, fields and outcrops
    rocky = biome_chunks("mountains", 4) + biome_chunks("highlands", 4) + biome_chunks("taiga", 4) + biome_chunks("alpine_meadow", 3) \
        + biome_chunks("giant_taiga", 3)
    if rocky:
        above = mossy_top = 0
        for ch in rocky:
            for lx in range(CS):
                for lz in range(CS):
                    hgt = ctx.wm.column(ch.cx * CS + lx, ch.cz * CS + lz)[0]
                    base = ((lx << 4) | lz) * H
                    for y in range(hgt + 1, min(H - 1, hgt + 7)):
                        v = ch.ids[base + y]
                        if v in (b("stone"), b("cobblestone"), b("mossy_cobblestone"), b("granite"), b("limestone")):
                            above += 1
                            if ch.ids[base + y + 1] == b("moss_carpet"):
                                mossy_top += 1
        check(above > 40 and mossy_top > 0, "boulders, boulder fields and outcrops of rock stand on the land (%d rock blocks above "
              "the ground, %d with moss on top)" % (above, mossy_top))
    # fallen logs: a log lying on the ground, moss on it, mushrooms by it
    woods = forest + dark + biome_chunks("giant_taiga", 3) + biome_chunks("taiga", 3) + biome_chunks("birch_forest", 3)
    lying = mossy = 0
    mush = 0
    for ch in woods:
        for lx in range(CS):
            for lz in range(CS):
                hgt = ctx.wm.column(ch.cx * CS + lx, ch.cz * CS + lz)[0]
                i = ((lx << 4) | lz) * H + hgt + 1
                if ch.ids[i] in LOGS and ch.meta[i] in (1, 2):
                    lying += 1
                    mossy += ch.ids[i + 1] == b("moss_carpet")
                if ch.ids[i] in (b("mushroom_brown"), b("mushroom_red")):
                    mush += 1
    check(lying > 10 and mossy > 0 and mush > 0, "fallen logs lie in the woods (%d log blocks on the ground, %d with moss on them; "
          "%d mushrooms)" % (lying, mossy, mush))

    # ---- grounded, in 3x3 blocks of wild chunks ------------------------------------------------------------------------
    t1 = time.time()
    floating, loose, n_areas = [], [], 0
    for biome in ("forest", "dark_forest", "giant_taiga", "taiga", "jungle", "savanna", "autumn_forest", "birch_forest", "meadow",
                  "plains", "mountains", "snowy_taiga", "wasteland", "highlands", "cherry_grove", "alpine_meadow", "tropical_beach",
                  "swamp", "beach", "bamboo_forest", "badlands", "desert", "volcanic", "tundra"):
        for (cx, cz) in sample(biome, 1):
            area = Area(ctx, cx, cz, gen)
            f, l = grounding(area)
            n_areas += 1
            floating += [(biome,) + c for c in f]
            loose += [(biome,) + c for c in l]
    for (gx, gz, gh, kind, _s, _sd) in [g[0] for g in giants.values() if g][:4]:
        f, l = grounding(Area(ctx, gx >> 4, gz >> 4, gen))
        n_areas += 1
        floating += [(kind,) + c for c in f]
        loose += [(kind,) + c for c in l]
    check(n_areas >= 10 and not floating, "every log, leaf and rock of the trees and features is joined to the ground (%d areas of 3x3 "
          "chunks; floating: %s)" % (n_areas, floating[:6] or "none"))
    check(not loose, "every plant and carpet stands on something solid, every vine and lichen hangs on something (%s; %.0fs)"
          % (loose[:6] or "all", time.time() - t1))

    # ---- the water's edge, pebble beaches, the caves ----------------------------------------------------------------
    shore = collections.Counter()
    water_bad = []
    lichen_bad = []
    cave_life = collections.Counter()
    pebble_beach = 0
    for (rx, rz) in shore_chunks(ctx):
        gen(rx, rz)
    for ch in list(cache.values()):
        for lx in range(CS):
            for lz in range(CS):
                x, z = ch.cx * CS + lx, ch.cz * CS + lz
                hgt, bi, info = ctx.wm.column(x, z)
                base = ((lx << 4) | lz) * H
                if info and info.get("water") is not None and info.get("road") is None:      # (a bridge's piers stand in it)
                    wl = info["water"]
                    for y in range(hgt + 1, wl + 1):
                        if ch.ids[base + y] not in (WATER_B, ICE):
                            water_bad.append((x, y, z, B.BLOCKS[ch.ids[base + y]]["name"]))
                    v = ch.ids[base + wl + 1] if wl + 1 < H else 0
                    if v in LOGS or v == BAMBOO or (v and B.SOLID[v] and B.SHAPE[v] == "cube" and v not in LEAVES):
                        water_bad.append((x, wl + 1, z, B.BLOCKS[v]["name"]))
                    shore["lily_pad"] += v == LILY
                else:
                    v = ch.ids[base + hgt + 1]
                    if v in (b("cattail"), b("reeds")):
                        shore[B.BLOCKS[v]["name"]] += 1
                    if BIOMES[bi] in ("beach", "tropical_beach", "river") and ch.ids[base + hgt] == b("gravel") and v == b("pebbles"):
                        pebble_beach += 1
                for y in range(3, hgt - 6):
                    v = ch.ids[base + y]
                    if v == LICHEN or (v in (b("glow_mushroom"), b("mushroom_brown"), b("mushroom_red")) and ch.ids[base + y - 1] != b("grass")):
                        cave_life[B.BLOCKS[v]["name"]] += 1
                for y in range(max(3, hgt - 6), hgt + 1):
                    if ch.ids[base + y] == LICHEN:
                        lichen_bad.append((x, y, z))
    check(not water_bad, "nothing grows in the water: every water column holds its water up to the surface, no trunk or rock "
          "stands in it (%s)" % (water_bad[:5] or "all clear"))
    check(shore["cattail"] + shore["reeds"] > 10 and shore["lily_pad"] > 5, "reeds and cattails at the water's edge, lily pads on "
          "the water (%s)" % dict(shore))
    check(pebble_beach > 0 or not by.get("beach"), "pebble beaches by the sea and the rivers (%d columns)" % pebble_beach)
    check(cave_life["glow_lichen"] > 20 and cave_life["glow_mushroom"] + cave_life["mushroom_brown"] + cave_life["mushroom_red"] > 5
          and not lichen_bad, "glow lichen and mushrooms in the caves, deep below the ground (%s; none near the surface)" % dict(cave_life))

    # ---- towns, roads ----------------------------------------------------------------------------------------------------
    from sentient.build.city_engine import plan_town
    real_towns = T2._towns
    T2._towns = lambda *a, **k: None                        # (the ground beneath: the town itself left unstamped)
    try:
        bad_town, cols_town = [], 0
        for t in sorted(hist.towns, key=lambda t: t["r"])[:3] + sorted(hist.towns, key=lambda t: -t["r"])[:1]:
            plan = plan_town(t, seed)
            cells = set(plan["streets"])
            for pl in plan["plots"]:
                for x in range(pl["x0"], pl["x1"] + 1):
                    for z in range(pl["z0"], pl["z1"] + 1):
                        cells.add((x, z))
            chunks = {}
            for (x, z) in cells:
                k = (x >> 4, z >> 4)
                if k not in chunks:
                    chunks[k] = G.generate(ctx, *k)
                ch = chunks[k]
                hgt, bi, info = ctx.wm.column(x, z)
                base = (((x & 15) << 4) | (z & 15)) * H
                cols_town += 1
                for y in range(hgt + 1, min(H - 1, hgt + 40)):
                    v = ch.ids[base + y]
                    if v and v not in (WATER_B, ICE, SNOW_L):
                        bad_town.append((t["id"], x, y, z, B.BLOCKS[v]["name"]))
                        break
        check(cols_town > 1000 and not bad_town, "nothing of the flora on the streets and plots of four towns (%d columns: %s)"
              % (cols_town, bad_town[:5] or "all clear"))
    finally:
        T2._towns = real_towns
    road_bad, road_cols = [], 0
    for ch in list(cache.values()):
        for lx in range(CS):
            for lz in range(CS):
                x, z = ch.cx * CS + lx, ch.cz * CS + lz
                hgt, bi, info = ctx.wm.column(x, z)
                if not info or info.get("road") is None or info.get("bridge") is not None or info.get("site") is not None:
                    continue
                road_cols += 1
                base = ((lx << 4) | lz) * H
                for y in (hgt + 1, hgt + 2):
                    v = ch.ids[base + y]
                    if v and v != SNOW_L:
                        road_bad.append((x, y, z, B.BLOCKS[v]["name"]))
    more = 0
    for rd in ctx.wm.roads[:12]:
        for (px, pz) in rd["pts"][::6]:
            px, pz = int(px), int(pz)
            if not (16 < px < size - 16 and 16 < pz < size - 16):
                continue
            ch = gen(px >> 4, pz >> 4)
            for lx in range(CS):
                for lz in range(CS):
                    x, z = ch.cx * CS + lx, ch.cz * CS + lz
                    hgt, bi, info = ctx.wm.column(x, z)
                    if not info or info.get("road") is None or info.get("bridge") is not None or info.get("site") is not None:
                        continue
                    more += 1
                    base = ((lx << 4) | lz) * H
                    for y in (hgt + 1, hgt + 2):
                        v = ch.ids[base + y]
                        if v and v != SNOW_L:
                            road_bad.append((x, y, z, B.BLOCKS[v]["name"]))
    check(road_cols + more > 200 and not road_bad, "roads stay open: nothing grows on them up to head height (%d road columns: %s)"
          % (road_cols + more, road_bad[:5] or "all clear"))

    # ---- cave mouths, sites of the lost age, wild structures ----------------------------------------------------------
    mouth_bad, mouth_cols = [], 0
    mouths = []
    for rx in range(2, size // 96 - 2, 2):
        for rz in range(2, size // 96 - 2, 2):
            for kind, data, open_n in T2._region_caves(ctx, rx, rz):
                if kind == "worm" and open_n:
                    mouths.append(data[0])
    for (px, py, pz, rad) in mouths[:14]:
        px, pz = int(px), int(pz)
        for x in range(px - 2, px + 3):
            for z in range(pz - 2, pz + 3):
                hgt, bi, info = ctx.wm.column(x, z)
                if info:
                    continue
                ch = gen(x >> 4, z >> 4)
                base = (((x & 15) << 4) | (z & 15)) * H
                mouth_cols += 1
                carved = ch.ids[base + hgt] == 0
                for y in range(max(2, hgt - 6), hgt + 3):
                    v = ch.ids[base + y]
                    plant = v and not B.SOLID[v] and v not in (WATER_B, LAVA) or v in CARPETS - {SNOW_L}
                    if v in FLORA_IDS or (carved and plant) or (v and y > hgt and B.SOLID[v] and B.SHAPE[v] == "cube"):
                        mouth_bad.append((x, y, z, B.BLOCKS[v]["name"]))
                        break
    check(mouth_cols > 50 and not mouth_bad, "nothing grows into the cave mouths (%d columns round %d mouths: %s)"
          % (mouth_cols, min(14, len(mouths)), mouth_bad[:4] or "all open"))
    real_pois, real_wild = T2._pois, T2._wild
    T2._pois = T2._wild = lambda *a, **k: None               # (the ground beneath them: the sites left unstamped)
    try:
        site_bad, site_cols, bare = [], 0, {}
        works = [(p["x"], p["z"], 14) for p in (getattr(ctx.wm, "pois", None) or [])[:4]]
        for rx in range(0, size // 256):
            for rz in range(0, size // 256):
                works += [(st["x"], st["z"], 7) for st in T2._wild_structures(ctx, rx, rz)][:1]
        for (wx, wz, wr) in works[:12]:
            for x in range(wx - wr, wx + wr + 1, 2):
                for z in range(wz - wr, wz + wr + 1, 2):
                    hgt, bi, info = ctx.wm.column(x, z)
                    k = (x >> 4, z >> 4)
                    if k not in bare:
                        bare[k] = G.generate(ctx, *k)
                    ch = bare[k]
                    base = (((x & 15) << 4) | (z & 15)) * H
                    site_cols += 1
                    for y in range(hgt + 1, min(H - 1, hgt + 30)):
                        if ch.ids[base + y] in FLORA_IDS:
                            site_bad.append((wx, wz, x, y, z, B.BLOCKS[ch.ids[base + y]]["name"]))
                            break
        check(site_cols > 200 and not site_bad, "no tree grows into a site of the lost age or a wild structure (%d sites, %d columns: %s)"
              % (min(12, len(works)), site_cols, site_bad[:4] or "all clear"))
    finally:
        T2._pois, T2._wild = real_pois, real_wild

    # ---- the same seed, the same chunks --------------------------------------------------------------------------------
    keys = sorted(cache)[:24]
    ctx_b = G.make_context(seed, wm.to_features(), hist.towns)
    same = all(_digest(G.generate(ctx_b, *k)) == _digest(cache[k]) for k in reversed(keys))
    check(same, "the same seed gives the same chunks, from a fresh context and in another order (%d chunks)" % len(keys))

    # ---- wildlife -------------------------------------------------------------------------------------------------------
    recs = [r for ch in cache.values() for r in ch.spawns if r.get("type") == "creature"]
    species = collections.Counter(r["species"] for r in recs)
    bad_rec = [r for r in recs if set(r) != {"type", "species", "x", "y", "z", "group"} or r["species"] not in FA.SPECIES
               or not FA.get(r["species"])["wild"]]
    check(all(bm in T2.FAUNA3 for bm in BIOMES) and all(FA.get(s) and FA.get(s)["wild"] for lst in T2.FAUNA3.values() for s, _w in lst),
          "every biome has its animals, all of them wild species of the catalogue (%d biomes)" % len(T2.FAUNA3))
    richer = sum(1 for bm in BIOMES if len(T2.FAUNA3[bm]) > len(T2.FAUNA.get(bm, ())))
    check(richer >= 15, "and more kinds of them than generation 2 had in %d biomes" % richer)
    misplaced = []
    for ch in cache.values():
        for r in ch.spawns:
            if r.get("type") != "creature":
                continue
            x, z = int(math.floor(r["x"])), int(math.floor(r["z"]))
            info = ctx.wm.column(x, z)[2]
            if info and info.get("site") is not None and FA.get(r["species"])["fight"] in ("hostile", "territorial"):
                misplaced.append(r)
    check(recs and not bad_rec and len(species) >= 12 and not misplaced,
          "spawn records exactly as before, of %d species (%d animals in %d chunks; %s)" % (len(species), len(recs), len(cache),
                                                                                         bad_rec[:2] or misplaced[:2] or "all good"))
    fish_dry = [r for r in recs if FA.lives_in_water(r["species"]) and not _wet(ctx, r)]
    groups = collections.defaultdict(list)
    for r in recs:
        groups[(r["group"], r["species"])].append(r)
    land_wet = []
    for (g, sp), rs in groups.items():
        if FA.lives_in_water(sp):
            continue
        x, z = sum(r["x"] for r in rs) / len(rs), sum(r["z"] for r in rs) / len(rs)
        # set down on dry ground: some dry column near the middle of the group is the ground they stand on
        # (dry ground: no water, road, lava or ice - and no town's levelled ground; its outskirts may be grazed by the
        #  peaceful kinds, terrain2._spawns3)
        def dry(info):
            if not info:
                return True
            if info.get("road") is not None or info.get("water") is not None or info.get("lava") is not None or info.get("ice"):
                return False
            return info.get("site") is None or info.get("site_k", 1.0) >= 0.6
        if not any(dry(ctx.wm.column(int(x) + dx, int(z) + dz)[2]) and ctx.wm.column(int(x) + dx, int(z) + dz)[0] + 1 == rs[0]["y"]
                   for dx in range(-4, 5) for dz in range(-4, 5)):
            land_wet.append((g, sp))
    check(not fish_dry and not land_wet, "fish are set in the water, the land's animals on dry ground (%d groups; %s)"
          % (len(groups), (fish_dry + land_wet)[:2] or "all"))

    # ---- people's eyes ---------------------------------------------------------------------------------------------------
    scan_checks(seed, ctx, hist, gen, [c for k, v in sorted(by.items()) if k not in ("ocean", "deep_ocean") for c in v[:1]])

    # ---- time -----------------------------------------------------------------------------------------------------------
    ts = sorted(gen_times)
    mean = sum(ts) / len(ts)
    print("     chunk generation: %d chunks, mean %.1f ms, median %.1f ms, 95th percentile %.1f ms, max %.1f ms"
          % (len(ts), mean * 1000, ts[len(ts) // 2] * 1000, ts[int(len(ts) * 0.95)] * 1000, ts[-1] * 1000))
    check(mean < 0.15, "a chunk generates in reasonable time (mean %.0f ms)" % (mean * 1000))
    return ctx, hist


def terrain_world_checks(seed, size):
    """The lands the default world may lack: bamboo groves, swamps, palm beaches (a tropical world), and the canyon country's
    rock formations (nothing grows into them)."""
    from sentient.world.genesis import create_world
    for opts in ({"terrain": "tropical"}, {"terrain": "canyonlands"}):
        t0 = time.time()
        wm, hist, _ = create_world(seed, size, options=opts, version=3)
        ctx = G.make_context(seed, wm.to_features(), hist.towns)
        by = wild_chunks(ctx, step=3)
        rnd = random.Random(seed + 1)
        cache = {}

        def gen(cx, cz):
            if (cx, cz) not in cache:
                cache[(cx, cz)] = G.generate(ctx, cx, cz)
            return cache[(cx, cz)]

        def chunks(biome, k):
            cells = by.get(biome) or []
            return [gen(*c) for c in rnd.sample(cells, min(k, len(cells)))]
        if opts["terrain"] == "tropical":
            bam = chunks("bamboo_forest", 3)
            n_bam = count(bam, [BAMBOO])
            tufts = sum(1 for ch in bam for i in range(1, len(ch.ids)) if ch.ids[i] == B.LEAVES["jungle"] and ch.ids[i - 1] == BAMBOO)
            check(not bam or (n_bam > 150 and tufts > 0), "bamboo groves, the tall stems with leaf tufts (%d stems blocks, %d tufts in "
                  "%d chunks)" % (n_bam, tufts, len(bam)))
            sw = chunks("swamp", 4)
            check(not sw or (count(sw, [B.LEAVES["willow"]]) > 0 and count(sw, [VINE]) > 0 and count(sw, [b("moss_carpet")]) > 0),
                  "swamps: weeping willows, swamp oaks hung with vines, moss (%d willow leaves, %d vines in %d chunks)"
                  % (count(sw, [B.LEAVES["willow"]]), count(sw, [VINE]), len(sw)))
            beach = chunks("tropical_beach", 6)
            bases = []
            for ch in beach:
                for lx in range(CS):
                    for lz in range(CS):
                        x, z = ch.cx * CS + lx, ch.cz * CS + lz
                        hgt = ctx.wm.column(x, z)[0]
                        i = ((lx << 4) | lz) * H + hgt + 1
                        if ch.ids[i] == B.LOG["palm"]:
                            bases.append((x, z))
            clustered = sum(1 for (x, z) in bases if any(0 < (x - a) ** 2 + (z - c) ** 2 <= 49 for (a, c) in bases))
            check(not beach or clustered >= 2, "palms stand in clusters on the tropical beaches (%d trunks, %d of them with another near)"
                  % (len(bases), clustered))
            jun = chunks("jungle", 3)
            check(not jun or (count(jun, [VINE]) > 50 and count(jun, [B.LOG["jungle"]]) > 100), "jungle trees hung with vines (%d vines)"
                  % count(jun, [VINE]))
        floating, loose, n = [], [], 0
        for biome in ("bamboo_forest", "swamp", "tropical_beach", "jungle", "badlands", "desert", "savanna", "mountains"):
            for (cx, cz) in rnd.sample(by.get(biome) or [], min(1, len(by.get(biome) or []))):
                f, l = grounding(Area(ctx, cx, cz, gen))
                floating += [(biome,) + c for c in f]
                loose += [(biome,) + c for c in l]
                n += 1
        if opts["terrain"] == "canyonlands":
            forms = [f for rx in range(size // T2.FORM_REGION) for rz in range(size // T2.FORM_REGION) for f in T2._region_forms(ctx, rx, rz)]
            grown = 0
            near = 0
            for f in [f for f in forms if f["kind"] in ("arch", "hoodoos")][:5]:
                fx, fz = int(f["x"]), int(f["z"])
                for x in range(fx - 11, fx + 12):
                    for z in range(fz - 11, fz + 12):
                        if (x - fx) ** 2 + (z - fz) ** 2 > 121:
                            continue
                        ch = gen(x >> 4, z >> 4)
                        base = (((x & 15) << 4) | (z & 15)) * H
                        near += 1
                        grown += sum(1 for y in range(2, H - 1) if ch.ids[base + y] in FLORA_IDS)
            check(near > 0 and grown == 0, "nothing grows into the canyon country's arches and hoodoos (%d blocks of flora in %d columns "
                  "round them)" % (grown, near))
        check(n >= 3 and not floating and not loose, "%s: everything grounded in %d areas (%s) - %.0fs" % (
            opts["terrain"], n, (floating + loose)[:4] or "all", time.time() - t0))


def _wet(ctx, r):
    x, z = int(math.floor(r["x"])), int(math.floor(r["z"]))
    for dx in (-3, 0, 3):
        for dz in (-3, 0, 3):
            h, bi, info = ctx.wm.column(x + dx, z + dz)
            if (info and info.get("water") is not None) or h < WATER:
                return True
    return False


def _digest(ch):
    import hashlib
    import json
    return hashlib.sha1(bytes(ch.ids) + bytes(ch.meta) + json.dumps(ch.spawns, sort_keys=True).encode() +
                        json.dumps({str(k): v for k, v in ch.tiles.items()}, sort_keys=True, default=str).encode()).hexdigest()


def scan_checks(seed, ctx, hist, gen, wild):
    """A person standing on a river bank, and in the middle of wild chunks, looks round (ai/landscape.scan_blocks): the new
    plants and features are plain blocks, the eyes see water, cave mouths and ore past them as before."""
    from sentient.ai import landscape as LS
    from sentient.sim.world import World

    class Person:
        crouch = False

        def __init__(self, pos):
            self.pos = pos

    wm = ctx.wm
    spots = []
    for (cx, cz) in shore_chunks(ctx, 30):
        for lx in range(2, 14):
            hit = None
            for lz in range(2, 14):
                x, z = cx * CS + lx, cz * CS + lz
                h, bi, info = wm.column(x, z)
                if info and info.get("water") is not None:
                    for dx, dz in ((3, 0), (-3, 0), (0, 3), (0, -3)):
                        h2, b2, i2 = wm.column(x + dx, z + dz)
                        if not T2._bad3(i2) and abs(h2 - info["water"]) <= 2:
                            hit = ("bank", x + dx, h2 + 1, z + dz)
                            break
                if hit:
                    break
            if hit:
                spots.append(hit)
                break
        if len(spots) >= 4:
            break
    for (cx, cz) in wild[:4]:
        x, z = cx * CS + 8, cz * CS + 8
        spots.append(("wild", x, wm.column(x, z)[0] + 1, z))
    tmp = tempfile.mkdtemp(prefix="g3scan_")
    w = World(tmp, seed, wm, hist.towns, use_processes=False)
    found = collections.defaultdict(collections.Counter)
    looks = 0
    err = None
    try:
        for (kind, x, y, z) in spots:
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    k = ((x >> 4) + i, (z >> 4) + j)
                    w.chunks[k] = gen(*k)
            p = Person([x + 0.5, float(y), z + 0.5])
            for k in range(16):
                res = LS.scan_blocks(w, p, k=k)
                looks += 1
                for key in ("ore", "cave", "water"):
                    found[kind][key] += len(res[key])
    except Exception as e:                                  # noqa: BLE001 - reported as the failure it is
        err = repr(e)
    finally:
        try:
            w.pool.shutdown(wait=False)
        except Exception:
            pass
    check(err is None and looks >= 16 and (found["bank"]["water"] > 0 or not any(s[0] == "bank" for s in spots)),
          "people look over the new land as before: water from the river banks, cave mouths and ore where they show (%d looks "
          "from %d places: %s%s)" % (looks, len(spots), {k: dict(v) for k, v in found.items()}, "; " + err if err else ""))


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 1234
    size = int(sys.argv[2]) if len(sys.argv) > 2 else 2048
    t0 = time.time()
    builder_checks()
    world_checks(seed, size)
    terrain_world_checks(seed, size)
    print("%s in %.0fs" % ("FAILED: %d" % len(FAILS) if FAILS else "all ok", time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
