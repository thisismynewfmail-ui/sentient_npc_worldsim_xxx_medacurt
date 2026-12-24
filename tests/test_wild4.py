"""What grows and lives in the wild of a generation-4 world (sentient/world/wild4.py, sim/kituse.py, sim/wildlife.py, sim/weather.py).

    python tests/test_wild4.py            (a minute)

  * a chunk is the same whoever makes it and whenever; a giant tree is whole across the chunks it stands in, and grows in no town;
  * one can walk up the stair somebody nailed round a redwood, from the ground to the lookout;
  * corals, kelp and weed stand in water, never out of it; every country has its own animals, the great swimmers deep water;
  * what a wild thing gives is taken once, and is there again after a while; a crystal wants a pickaxe; a cut frond leaves water;
  * a whale changes its depth and comes up to blow, a dolphin leaps and comes down in the water; nobody swims out of it;
  * snow buries the small plants and gives them back, and lasting snow lies where the generator laid it.
"""
import collections
import math
import os
import random
import shutil
import sys
import tempfile
import time
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import test_androids as T                                                 # noqa: E402

check = T.check


class Grown:
    """Chunks straight from the generator, as a world to walk in."""

    def __init__(self, ctx):
        self.ctx, self.c = ctx, {}

    def chunk(self, cx, cz):
        from sentient.world import gen
        if (cx, cz) not in self.c:
            self.c[(cx, cz)] = gen.generate(self.ctx, cx, cz)
        return self.c[(cx, cz)]

    def get(self, x, y, z):
        return self.chunk(x >> 4, z >> 4).get(x & 15, y, z & 15) if 0 <= y < 192 else 0

    def get_meta(self, x, y, z):
        return self.chunk(x >> 4, z >> 4).get_meta(x & 15, y, z & 15) if 0 <= y < 192 else 0

    def get_tile(self, x, y, z):
        return None


def grown(s):
    from sentient.ai import nav
    from sentient.world import blocks as B, fauna as FA, gen, kit as K, wild4 as W4
    from sentient.world.worldmap import BIOMES
    wm = s.wm
    ctx = gen.make_context(s.seed, wm.to_features(), s.towns)
    G = Grown(ctx)
    a = [gen.generate(ctx, cx, cz) for cx, cz in ((9, 40), (77, 12), (100, 101))]
    b = [gen.generate(gen.make_context(s.seed, wm.to_features(), s.towns), cx, cz) for cx, cz in ((9, 40), (77, 12), (100, 101))]
    check(all(p.ids == q.ids and p.meta == q.meta and p.spawns == q.spawns for p, q in zip(a, b)), "a chunk is the same whenever it is made")

    # ---- the giants
    all_ = W4.titans_near(ctx.wm, s.seed, ctx.towns, wm.size / 2, wm.size / 2, wm.size)
    kinds = collections.Counter(t[3] for t in all_)
    check(len(all_) >= 8 and len(kinds) >= 3, "giant trees stand in the world: %s" % dict(kinds))
    near = [t for t in all_ for q in s.towns if not q.get("destroyed") and math.hypot(q["x"] - t[0], q["z"] - t[1]) < q["r"] + 8]
    check(not near, "none in a town %s" % near[:3])
    torn, walk = [], []
    for kind in kinds:
        x, z, h, _k = next(t for t in all_ if t[3] == kind)
        logs = set(B.LOG.values())
        seen = {(x, y, z) for y in range(h + 1, h + 30) if G.get(x, y, z) in logs} or {(x + dx, h + 6, z + dz) for dx in range(-7, 8) for dz in range(-7, 8) if G.get(x + dx, h + 6, z + dz) in logs}
        todo = list(seen)
        while todo:
            q = todo.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        n = (q[0] + dx, q[1] + dy, q[2] + dz)
                        if n not in seen and abs(n[0] - x) < 24 and abs(n[2] - z) < 24 and h < n[1] < h + 70 and G.get(*n) in logs:
                            seen.add(n)
                            todo.append(n)
        chunks = {(q[0] >> 4, q[2] >> 4) for q in seen}
        # (whole: what lies on one side of a chunk's edge goes on on the other)
        if len(seen) < 300 or max(q[1] for q in seen) < h + 14:
            torn.append((kind, len(seen), max(q[1] for q in seen) - h))
        if kind == "redwood":
            deck = next((y for y in range(h + 14, h + 26) if sum(G.get(x + dx, y, z + dz) == B.PLANKS["oak"] for dx in range(-9, 10) for dz in range(-9, 10)) > 40), None)
            half = B.STEP_OF.get(B.PLANKS["oak"])
            steps = [(cx, y, cz) for cx in range(x - 13, x + 14) for cz in range(z - 13, z + 14) for y in range(h - 3, deck + 1) if G.get(cx, y, cz) in (B.PLANKS["oak"], half)]
            low = min(steps, key=lambda c: c[1])
            last = [c for c in steps if G.get(*c) == half and c[1] >= deck - 1]
            top = [(cx, deck + 1, cz) for cx in range(x - 9, x + 10) for cz in range(z - 9, z + 10) if G.get(cx, deck, cz) == B.PLANKS["oak"] and nav.node_ok(G, cx, deck + 1, cz)]
            top = [c for c in top if last and min(math.dist(c, q) for q in last) > 4.0]
            top.sort(key=lambda c: min(math.dist(c, q) for q in last))
            # (from the ground a few steps off the foot of the stair)
            for cx in range(low[0] - 4, low[0] + 5):
                for cz in range(low[2] - 4, low[2] + 5):
                    y = next((yy for yy in range(low[1] + 3, low[1] - 5, -1) if B.SOLID[G.get(cx, yy, cz)]), None)
                    if y is None or len(walk) >= 5 or any(walk) or math.hypot(cx - low[0], cz - low[2]) < 3 or G.get(cx, y, cz) in (B.PLANKS["oak"], half) or not nav.node_ok(G, cx, y + 1, cz):
                        continue
                    path = nav.PathSearch(G, (cx, y + 1, cz), top[0], max_nodes=40000, near=1.5).run() if top else None
                    walk.append(bool(path) and path[-1][1] >= deck)
            check(any(walk), "one can walk up the redwood to its lookout, %s blocks up (%d places to start from tried)" % (deck and deck - h, len(walk)))
    check(not torn, "each is one tree, across all its chunks %s" % torn)

    # ---- under water, and who lives where
    wet = {B.KIT_ID[d["kind"]]: d["kind"] for d in K.DEFS if d.get("wet")}
    rng = random.Random(7)
    dry, seen, spots, folk, shallow, astray = [], collections.Counter(), [], collections.Counter(), [], []
    for x in range(40, wm.size - 40, 64):
        for z in range(40, wm.size - 40, 64):
            spots.append((x, z))
    rng.shuffle(spots)
    seas = [q for q in spots if BIOMES[wm.column(*q)[1]] in ("ocean", "deep_ocean")][:60]
    for x, z in seas + [q for q in spots if q not in seas][:120]:
        ch = G.chunk(x >> 4, z >> 4)
        for i, v in enumerate(ch.ids):
            if v in wet:
                col, y = divmod(i, 192)
                seen[wet[v]] += 1
                up = ch.ids[i + 1]
                if up == 0 or not (B.WATERY and up in B.WATERY or B.IS_LIQUID[up]):
                    dry.append((wet[v], ch.cx * 16 + (col >> 4), y, ch.cz * 16 + (col & 15)))
        for sp in ch.spawns:
            if sp.get("type") != "creature":
                continue
            d = FA.get(sp["species"])
            folk[sp["species"]] += 1
            q = wm.column(int(sp["x"]), int(sp["z"]))
            if d["move"] == "swim":
                y = int(sp["y"])
                if sp["species"] in W4.DEEP and (q[2] or {}).get("water", 47) - q[0] < W4.DEEP[sp["species"]] - 4:
                    shallow.append((sp["species"], q[0]))
                if not B.IS_LIQUID[G.get(int(sp["x"]) , y, int(sp["z"]))]:
                    astray.append((sp["species"], round(sp["x"]), y, round(sp["z"])))
            elif d["fight"] in ("hostile", "territorial") and (q[2] or {}).get("site") is not None and (q[2] or {}).get("site_k", 1) < 0.6:
                astray.append((sp["species"], "in a town", q[2]["site"]))
    check(len(seen) >= 6 and not dry, "%d things grow under water, all of them in it (%s) %s" % (sum(seen.values()), ", ".join(sorted(seen)), dry[:4]))
    check(not shallow, "the great swimmers live in deep water %s" % shallow[:4])
    check(len(astray) <= 0.1 * sum(folk.values()), "nobody starts out of their element, or wild in a town (%d of %d: %s)" % (len(astray), sum(folk.values()), astray[:4]))
    check(len(folk) >= 16, "%d kinds of animal met in %d chunks" % (len(folk), len(seas) + 120))
    miss = [(b_, sp) for b_, l_ in W4.FAUNA4.items() for sp, _w in l_ if FA.get(sp) is None or b_ not in BIOMES]
    check(not miss and len({sp for l_ in W4.FAUNA4.values() for sp, _w in l_}) >= 50, "every country's animals are known ones, %d kinds in all %s" % (len({sp for l_ in W4.FAUNA4.values() for sp, _w in l_}), miss))
    return ctx


def gathered(s, h):
    from sentient.items import items as I
    from sentient.world import blocks as B, kit as K
    w, p, it = s.world, s.player, s.interact
    h.goto(list(p.pos))
    x, y, z = int(p.pos[0]) + 2, int(p.pos[1]) + 24, int(p.pos[2]) + 2
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            w.set(x + dx, y - 1, z + dz, B.bid("stone"), 0)
            for dy in range(0, 6):
                w.set(x + dx, y + dy, z + dz, 0, 0)
    was, p.pos = list(p.pos), [x + 0.5, float(y), z - 0.6]
    conn = {"ws": None}

    def count(k):
        return sum(q["n"] for q in p.inv.slots if q and q["k"] == k)

    def use(kind, v=1):
        w.set(x, y, z, B.KIT_ID[kind], K.meta(0, v))
        it.use_block(conn, {"x": x, "y": y, "z": z})
    out = {}
    for kind, item in (("agave", "agave_heart"), ("barrel_cactus", "cactus_fruit"), ("kelp", "kelp_frond"), ("giant_clam", "clam_meat"), ("thistle", "flax_fiber"), ("beach_shells", "shell_grit")):
        w.set(x, y, z, 0, 0)
        n0 = count(item)
        use(kind)
        n1 = count(item)
        it.use_block(conn, {"x": x, "y": y, "z": z})
        n2 = count(item)
        s.clock.t += 1200.0 * 8
        it.use_block(conn, {"x": x, "y": y, "z": z})
        out[kind] = (n1 - n0, n2 - n1, count(item) - n2)
    check(all(a >= 1 and b == 0 and c >= 1 for a, b, c in out.values()), "a wild thing gives what it has once, and again when it has grown %s" % out)
    w.set(x, y, z, 0, 0)
    gems = lambda: sum(q["n"] for q in p.inv.slots if q and q["k"].startswith("gem_"))                                  # noqa: E731
    p.inv.slots[p.hotbar] = None
    g0 = gems()
    use("crystal_cluster", 3)
    g1 = gems()
    p.inv.slots[p.hotbar] = I.make("iron_pickaxe" if I.get("iron_pickaxe") else next(k for k in I.ITEMS if "pickaxe" in k), 1)
    it.use_block(conn, {"x": x, "y": y, "z": z})
    check(g1 == g0 and gems() > g1, "a crystal wants a pickaxe (%d, then %d)" % (g1 - g0, gems() - g1))
    # a frond that is cut leaves water, not a hole; what grew above it goes with it
    water = B.bid("water")
    for yy in range(y, y + 4):
        for dx in range(-1, 2):
            for dz in range(-1, 2):
                w.set(x + dx, yy, z + dz, water, 0)
    for yy in range(y, y + 3):
        w.set(x, yy, z, B.KIT_ID["kelp"], K.meta(0, 1))
    s.break_block(x, y + 1, z, cause=("player", p.id))
    check([w.get(x, yy, z) for yy in range(y, y + 3)] == [B.KIT_ID["kelp"], water, water], "a frond that is cut leaves water where it was, and takes what grew on it")
    for yy in range(y - 1, y + 6):
        for dx in range(-3, 4):
            for dz in range(-3, 4):
                w.set(x + dx, yy, z + dz, 0, 0)
    p.pos = was


class Tank:
    """Forty by forty of sea, thirty deep, over sand."""

    def __init__(self):
        from sentient.world import blocks as B
        self.water, self.sand = B.bid("water"), B.bid("sand")

    def get(self, x, y, z):
        if not (0 <= x < 40 and 0 <= z < 40) or y < 10:
            return self.sand
        return self.water if y < 40 else 0

    def get_meta(self, x, y, z):
        return 0

    def get_tile(self, x, y, z):
        return None


def swimming(s):
    from sentient.sim import wildlife as WL
    from sentient.sim.creatures import Creature
    tank = Tank()
    mind = object.__new__(WL.WildMind)
    mind.m = SimpleNamespace(rt=0.0)
    mind.s = SimpleNamespace(world=tank)
    mind.rng = random.Random(3)
    mind.night = False
    res = {}
    for sp, secs in (("whale", 420.0), ("dolphin", 240.0), ("fish", 90.0), ("jellyfish", 90.0), ("shark", 90.0)):
        c = Creature(sp, [20.0, 24.0, 20.0], rng=random.Random(5))
        c.yaw = 0.7
        ys, blows, leaps, out, last, was = [], 0, 0, 0, -9.0, False
        for k in range(int(secs / 0.05)):
            mind.m.rt += 0.05
            if k % 40 == 0:
                c.yaw += mind.rng.uniform(-0.5, 0.5)
            if not getattr(c, "leap", False):
                v = c.spec["walk"]
                c.vel[0], c.vel[2] = -math.sin(c.yaw) * v, -math.cos(c.yaw) * v
            mind._swim(c, 0.05)
            ys.append(c.pos[1])
            lp = getattr(c, "leap", False)
            leaps += lp and not was
            was = lp
            b_ = getattr(c, "blow", -9.0)
            blows += b_ != last
            last = b_
            if not lp and tank.get(int(math.floor(c.pos[0])), int(math.floor(c.pos[1])), int(math.floor(c.pos[2]))) != tank.water:
                out += 1
        res[sp] = (round(min(ys), 1), round(max(ys), 1), blows, leaps, out)
    check(all(v[4] == 0 for v in res.values()), "nobody swims out of the water %s" % {k: v[4] for k, v in res.items()})
    check(all(v[1] - v[0] > 3.0 for v in res.values()), "each goes down and comes up again (lowest, highest: %s)" % {k: v[:2] for k, v in res.items()})
    check(res["whale"][2] >= 3 and res["dolphin"][2] >= 5, "those that breathe come up for it (the whale %d times, the dolphin %d)" % (res["whale"][2], res["dolphin"][2]))
    check(res["dolphin"][3] >= 1 and res["dolphin"][1] > 40.0 and res["whale"][3] == 0, "and a dolphin leaps clear of it, %d times, %.1f over the water" % (res["dolphin"][3], res["dolphin"][1] - 40.0))


def snowed(s, ctx):
    from sentient.sim import weather as W
    from sentient.world import blocks as B, gen, kit as K
    from sentient.world.worldmap import BIOMES
    wx, wm = s.weather, s.wm
    n = wx.G * wx.G
    was = wx.snow, wx.frost
    wx.snow, wx.frost = [0.0] * n, [0.0] * n
    # high ground in a country where it lasts: as the generator laid it, the weather leaves it
    high = next(((x, z) for x in range(24, wm.size - 24, 24) for z in range(24, wm.size - 24, 24) if wm.column(x, z)[0] >= 124 and BIOMES[wm.column(x, z)[1]] in W.PERM_HIGH[4][1]), None)
    if high:
        ch = gen.generate(ctx, high[0] >> 4, high[1] >> 4)
        n0 = sum(1 for v in ch.ids if v == W.SNOW)
        ed = wx._sync(ch, False, wx.snow, wx.frost)[0]
        check(wx.gen == 4 and n0 > 20 and ed <= 12, "lasting snow lies where the generator laid it (%d layers at %s; the weather changed %d)" % (n0, high, ed))
    else:
        print("     (no high ground of that kind in this world)")
    from sentient.world.chunk import Chunk
    c = Chunk(3, 3)
    c.biomes = bytes([BIOMES.index("meadow")]) * 256
    for lx in range(16):
        for lz in range(16):
            c.set(lx, 60, lz, B.bid("grass"))
    for i, k in enumerate(("thistle", "toadstools", "broadleaf", "vein_mat")):
        c.set(3 + i * 3, 61, 5, B.KIT_ID[k], K.meta(i, 5))
    c.recompute_heightmap() if hasattr(c, "recompute_heightmap") else None
    before = bytes(c.ids.tobytes()), bytes(c.meta)
    wx._sync(c, False, [2.5] * n, [0.0] * n)
    laid = sum(1 for lx in range(16) for lz in range(16) if c.get(lx, 61, lz) == W.SNOW)
    wx._sync(c, False, [0.0] * n, [0.0] * n)
    check(laid == 256 and (bytes(c.ids.tobytes()), bytes(c.meta)) == before, "snow lies over the small plants too, and gives them back as they were (%d of 256 columns)" % laid)
    wx.snow, wx.frost = was


def main():
    t0 = time.time()
    data = tempfile.mkdtemp(prefix="wild4_")
    app, s = T.make_world(data)
    h = T.Harness(data, s)
    check(s.wm.worldgen >= 4, "the world is one of generation 4")
    ctx = grown(s)
    h.tick(0.5)
    gathered(s, h)
    swimming(s)
    snowed(s, ctx)
    print("\n%s in %.0f s" % ("ALL PASSED" if not T.FAILS else "%d FAILED:\n  " % len(T.FAILS) + "\n  ".join(T.FAILS), time.time() - t0), flush=True)
    shutil.rmtree(data, ignore_errors=True)
    T.leave(1 if T.FAILS else 0)


if __name__ == "__main__":
    main()
