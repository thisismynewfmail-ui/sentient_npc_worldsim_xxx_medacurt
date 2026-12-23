"""Scenes for the studio (tools/studio/shoot.mjs): a flat patch of ground to put blocks on, written as the server sends chunks.

    from tools.studio.scene import Scene, shoot
    s = Scene(64, 48); s.put(x, y, z, "k_chair", meta); s.stamp(blueprint, x, y, z); shoot(s, [{"name": "a", "eye": [...], "look": [...]}], "out")
"""
import json
import os
import struct
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
from sentient.world import blocks as B, kit as KIT     # noqa: E402
from sentient.world.chunk import Chunk, H              # noqa: E402

G = 63            # the ground's top block


class Scene:
    def __init__(self, w=64, d=64, ground="grass", biome=4):
        self.w, self.d = w, d
        self.chunks = {}
        self.x0, self.z0 = 32, 32
        for cx in range(0, (w + 95) // 16 + 1):
            for cz in range(0, (d + 95) // 16 + 1):
                c = Chunk(cx, cz)
                c.biomes = bytes([biome]) * 256
                self.chunks[(cx, cz)] = c
        self.fill(-32, -3, -32, w + 31, -2, d + 31, "dirt")
        self.fill(-32, -1, -32, w + 31, -1, d + 31, ground)

    # scene coordinates: x, z from 0 at the patch's corner, y from 0 on the ground
    def put(self, x, y, z, name, meta=0, tile=None):
        bid = B.bid(name) if isinstance(name, str) else name
        X, Y, Z = x + self.x0, y + G + 1, z + self.z0
        c = self.chunks.get((X >> 4, Z >> 4))
        if c is None or not 0 <= Y < H:
            return
        c.set(X & 15, Y, Z & 15, bid, meta)
        if tile:
            c.set_tile(X & 15, Y, Z & 15, tile)

    def fill(self, x0, y0, z0, x1, y1, z1, name, meta=0):
        bid = B.bid(name)
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                X, Z = x + self.x0, z + self.z0
                c = self.chunks.get((X >> 4, Z >> 4))
                if c is None:
                    continue
                for y in range(y0, y1 + 1):
                    c.set(X & 15, y + G + 1, Z & 15, bid, meta)

    def kit(self, x, y, z, kind, face=0, v=0):
        self.put(x, y, z, KIT and B.KIT_ID[kind], KIT.meta(face, v))

    def world(self, x, y, z):
        return [x + self.x0, y + G + 1, z + self.z0]

    def write(self, path):
        with open(path, "wb") as f:
            f.write(struct.pack("<I", len(self.chunks)))
            for c in self.chunks.values():
                c.recompute_heightmap()
                b = c.to_client()
                f.write(struct.pack("<I", len(b)) + b)


def shoot(scene, shots, out, reg=None):
    """Write the scene and take the shots (eye and look in the scene's coordinates)."""
    os.makedirs(out, exist_ok=True)
    scene.write(os.path.join(out, "scene.bin"))
    q = []
    for s in shots:
        s = dict(s)
        s["eye"], s["look"] = scene.world(*s["eye"]), scene.world(*s["look"])
        if "cut" in s:
            s["cut"] += (G + 1) if isinstance(scene, Scene) else 0
        if s.get("beasts"):
            s["beasts"] = [dict(b, at=scene.world(*b["at"])) for b in s["beasts"]]
        q.append(s)
    with open(os.path.join(out, "shots.json"), "w") as f:
        json.dump(q, f)
    cmd = ["node", os.path.join(ROOT, "tools/studio/shoot.mjs"), os.path.join(out, "scene.bin"), os.path.join(out, "shots.json"), out]
    return subprocess.run(cmd + ([reg] if reg else [])).returncode


class Ground:
    """A piece of a real world for the studio: the chunks its generator makes, in the world's own coordinates.

        g = Ground(gen.make_context(seed, features, towns), 1200, 640, 90)      # the chunks within 90 blocks of a point
        shoot(g, [{"name": "a", "eye": [...], "look": [...]}], "out")
    """

    def __init__(self, ctx, x, z, r, procs=3):
        import multiprocessing as mp
        from sentient.world import gen
        cells = [(cx, cz) for cx in range((int(x) - r) // 16, (int(x) + r) // 16 + 1) for cz in range((int(z) - r) // 16, (int(z) + r) // 16 + 1)]
        global _CTX
        _CTX = ctx
        if procs > 1:
            with mp.get_context("fork").Pool(procs) as pool:
                out = pool.map(_gen_cell, cells, chunksize=6)
            self.chunks = {(t[0], t[1]): Chunk.from_worker(t) for t in out}
        else:
            self.chunks = {c: gen.generate(ctx, *c) for c in cells}

    def world(self, x, y, z):
        return [x, y, z]

    def top(self, x, z):
        c = self.chunks.get((int(x) >> 4, int(z) >> 4))
        return c.heightmap[((int(x) & 15) << 4) | (int(z) & 15)] if c else 64

    write = Scene.write


_CTX = None


def _gen_cell(c):
    from sentient.world import gen
    return gen.generate(_CTX, *c).to_worker()
