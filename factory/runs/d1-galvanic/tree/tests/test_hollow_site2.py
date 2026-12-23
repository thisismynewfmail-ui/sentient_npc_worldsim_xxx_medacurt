"""Siting generator v2's hives (sentient/hollow/site.py; docs/factory-design/design/layout.md 18) on synthetic land:

  * a world map stand-in whose columns come from a function (flat land, a valley, a river, a road, a town site, a lake, an
    ancient site), its segments indexed as the real map's are; a session stand-in with a world of chunks (touched or
    saved ones refuse);
  * flat land at 64 beside a town: the cheap loop (candidates2) finds spots and the first passes the exact checks and the
    cover sweep (check2) - spaced from the town, out of its sight rules, the gate turned away from it;
  * the floor at 50 (too low for the decks) -> no spot; F6 refuses "height";
  * a river 10 blocks beyond the compound but across a deep wing -> "water" (the old 5-point sample never saw it);
  * a road over a deep wing only -> accepted; over the compound -> "road";
  * a valley under a deck-1 wing (the land below the wing's lining + 3) -> "cover";
  * a town site within r * 1.65 + 8 of the extent, or an ancient site -> "site"; a lake -> "water";
  * two hives: the loop never puts a centre within max(320, half_a + half_b + 64) of another; extents within 16 -> "hive";
  * F6 "Hive here" (here_reason2): each refusal - height, water, road, site, hive, cover, changed - and acceptance where the
    rolled siting would refuse for the town beside it.

    python tests/test_hollow_site2.py
"""
import math
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    t0 = time.time()
    from sentient.core.rng import seg_dist
    from sentient.world.worldmap import WorldMap, BIOME_ID
    from sentient.hollow import site as S
    from sentient.hollow import hive_gen2 as G2

    class Land(WorldMap):
        """A world map whose ground is a function; rivers, roads, lakes, town sites and ancient sites as the real map keeps
        them (column() puts water in a river's bed and a lake, a road's flag on a road)."""

        def __init__(self, size=2048, h=64):
            WorldMap.__init__(self, 7, size)
            self.h0 = h
            self.dips = []                   # (x, z, r, depth): valleys
            self.pois = []
            self.rebuild_index()

        def column(self, x, z, fields=None):
            h = float(self.h0)
            for (vx, vz, r, dep) in self.dips:
                d = math.hypot(x - vx, z - vz)
                if d < r:
                    h -= dep
            info = None
            for rv in self.rivers:
                for i in range(len(rv["pts"]) - 1):
                    a, b = rv["pts"][i], rv["pts"][i + 1]
                    if seg_dist(x, z, a[0], a[1], b[0], b[1])[0] < rv["w"][i]:
                        h = 44
                        info = {"water": 47}
            for lk in self.lakes:
                if math.hypot(x - lk["x"], z - lk["z"]) < lk["r"]:
                    h = 42
                    info = {"water": lk["level"]}
            for rd in self.roads:
                for i in range(len(rd["pts"]) - 1):
                    a, b = rd["pts"][i], rd["pts"][i + 1]
                    if seg_dist(x, z, a[0], a[1], b[0], b[1])[0] < rd["w"]:
                        info = dict(info or {})
                        info["road"] = 0
            return int(math.floor(h)), BIOME_ID["plains"], info

    class Chunk:
        def __init__(self, touched=False):
            self.touched = touched

    class World:
        def __init__(self):
            self.chunks = {}
            self.saved = set()

        def _chunk_path(self, cx, cz):
            return "/nonexistent/hollow_site2/%d.%d" % (cx, cz) if (cx, cz) not in self.saved else __file__

    class Player:
        pos = [10.0, 65.0, 10.0]

    class Sess:
        def __init__(self, wm, towns):
            self.wm = wm
            self.towns = towns
            self.world = World()
            self.player = Player()

    # the plans' geometry: a medium hive (seed 1234) - its extent and its cover map
    built = G2.build_meta_and_cover(1234, "harvest", "medium")
    ext = tuple(built["extent"])
    cover = built["cover"]
    EXT = G2.EXTENT_BOX["medium"]
    half = G2.half_of("medium")
    check(built["half"] <= half and all(EXT[k] <= ext[k] for k in (0, 1)) and all(EXT[k] >= ext[k] for k in (2, 3)),
          "the size's extent box holds the plan's extent (plan %s in %s; half %d <= %d)" % (ext, EXT, built["half"], half))
    wings = [(x, z) for (x, z), c in cover.items() if c == -8]
    check(len(cover) > 2000 and wings and min(cover.values()) < -20,
          "the cover map: %d columns outside the compound, %d under deck 1's wings (top lining -8)" % (len(cover), len(wings)))

    town = {"id": "t1", "x": 1024, "z": 1024, "r": 40, "type": "village", "name": "Testholm"}

    def fresh(h=64):
        wm = Land(h=h)
        return wm, Sess(wm, [town])

    def site_of(sess, rng_seed=1, hives=()):
        rng = random.Random(rng_seed)
        cands = S.run_iter(S.candidates2(sess, town, rng, EXT, half, hives=list(hives)))
        for c in cands:
            why = S.run_iter(S.check2(sess, c, ext, cover, hives=list(hives)))
            if why is None:
                return c, cands
        return None, cands

    # -- flat land: a site ------------------------------------------------------------------------------------------
    wm, sess = fresh()
    t1 = time.time()
    c, cands = site_of(sess)
    dt = time.time() - t1
    check(c is not None, "flat land at 64: a site (%s; %d candidates, %.2f s)" % (c and (c["x"], c["z"], c["y"], c["rot"]), len(cands), dt))
    if c is not None:
        d = math.hypot(c["x"] - town["x"], c["z"] - town["z"])
        check(d >= town["r"] * 1.6 + S.COMPOUND + 30 and c["y"] == 64 and
              S.features_reason(sess, c["x"], c["z"], c["rot"], ext) is None,
              "spaced from the town as a v1 compound (%.0f >= %.0f), its halls clear of the town's ground, its floor the land's (%d)"
              % (d, town["r"] * 1.6 + S.COMPOUND + 30, c["y"]))
        dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]
        gx, gz = dirs[c["rot"]]
        check(gx * (c["x"] - town["x"]) + gz * (c["z"] - town["z"]) > 0, "its gate turned away from the town (rot %d)" % c["rot"])
    # determinism: the same rng, the same spots
    wm2, sess2 = fresh()
    c2, _ = site_of(sess2)
    check(c2 == c, "the same land and seed give the same site")

    # -- too low ------------------------------------------------------------------------------------------------------
    wm, sess = fresh(h=50)
    c, cands = site_of(sess)
    check(c is None and not cands, "the land at 50: no spot (the decks would reach the lava)")
    check(S.run_iter(S.here_reason2(sess, 1300, 1300, 50, 0, ext, cover)) == "height", "F6 at 50: refused 'height'")
    check(S.run_iter(S.here_reason2(sess, 1300, 1300, 106, 0, ext, cover)) == "height", "F6 at 106: refused 'height'")

    # a spot to check things at: the compound at (1300, 1300), rot 0 (local x -> world x - 30)
    X, Z, Y = 1300, 1300, 64

    def wx(lx):
        return X - 30 + lx

    def wz(lz):
        return Z - 30 + lz

    # -- a river beyond the compound but across a deep wing ------------------------------------------------------
    wm, sess = fresh()
    check(S.features_reason(sess, X, Z, 0, ext) is None and S.run_iter(S.cover_iter(wm, X, Z, Y, 0, cover)) is None,
          "the bare spot passes the exact checks and the cover sweep")
    rx = wx(65 + 10)                                   # 10 beyond the skirt's east edge, over the east wings
    wm.rivers = [{"pts": [(rx, wz(-60)), (rx, wz(120))], "w": [4.0, 4.0]}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) == "water", "a river 10 blocks past the compound, across a deep wing: 'water'")
    check(S.run_iter(S.here_reason2(sess, X, Z, Y, 0, ext, cover)) == "water", "F6 there: refused 'water'")
    far = wx(ext[2] + 8 + 4 + 14 + 3)                  # beyond the extent + 8 + width + bank
    wm.rivers = [{"pts": [(far, wz(-60)), (far, wz(120))], "w": [4.0, 4.0]}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) is None, "a river clear of the extent (+ 8 + its width + 14): accepted")

    # -- roads ----------------------------------------------------------------------------------------------------------
    wm, sess = fresh()
    rdx = wx(80)                                       # over the east wings only (the compound ends at 65)
    wm.roads = [{"a": "t1", "b": "t2", "pts": [(rdx, wz(-60)), (rdx, wz(120))], "w": 3, "h": [64, 64]}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) is None and S.run_iter(S.cover_iter(wm, X, Z, Y, 0, cover)) is None,
          "a road over a deep wing only: accepted (the rock over the wing is checked, not the road)")
    wm.roads = [{"a": "t1", "b": "t2", "pts": [(wx(40), wz(-60)), (wx(40), wz(120))], "w": 3, "h": [64, 64]}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) == "road", "a road over the compound: 'road'")

    # -- a valley under a deck-1 wing -----------------------------------------------------------------------------
    wm, sess = fresh()
    vx, vz = wings[len(wings) // 2]
    wm.dips = [(wx(vx) + 0.5, wz(vz) + 0.5, 2.5, 6)]     # the land 6 down: 58 < 64 - 8 + 3
    check(S.features_reason(sess, X, Z, 0, ext) is None and S.run_iter(S.cover_iter(wm, X, Z, Y, 0, cover)) == "cover",
          "a valley under a deck-1 wing (the land at 58, the wing's lining at 56 + 3 wanted): 'cover'")
    check(S.run_iter(S.here_reason2(sess, X, Z, Y, 0, ext, cover)) == "cover", "F6 there: refused 'cover'")
    wm.dips = [(wx(vx) + 0.5, wz(vz) + 0.5, 2.5, 5)]     # 59: exactly three natural blocks over the lining
    check(S.run_iter(S.cover_iter(wm, X, Z, Y, 0, cover)) is None, "the land 5 down over the same wing: enough rock")
    # the cover sweep turns with the hive
    wm.dips = [(wx(vx) + 0.5, wz(vz) + 0.5, 2.5, 6)]
    ok_rot = 0
    from sentient.build.blueprint import rotate_xz
    for rot in (1, 2, 3):
        rx_, rz_ = rotate_xz(vx, vz, 60, 60, rot)
        wm.dips = [(X - 30 + rx_ + 0.5, Z - 30 + rz_ + 0.5, 2.5, 6)]
        if S.run_iter(S.cover_iter(wm, X, Z, Y, rot, cover)) == "cover":
            ok_rot += 1
    check(ok_rot == 3, "the cover sweep turns with the hive (the same wing's valley found at rot 1, 2, 3: %d)" % ok_rot)

    # -- town sites, ancient sites, lakes ---------------------------------------------------------------------------
    wm, sess = fresh()
    rw = S.world_rect(X, Z, 0, ext, pad=8.0)
    sr = 30.0
    wm.sites = [{"x": rw[2] + 1 + sr * 1.65 - 4, "z": Z, "h": 64, "r": sr}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) == "site", "a town site within r * 1.65 + 8 of the extent: 'site'")
    check(S.run_iter(S.here_reason2(sess, X, Z, Y, 0, ext, cover)) == "site", "F6 there: refused 'site'")
    wm.sites = [{"x": rw[2] + 1 + sr * 1.65 + 10, "z": Z, "h": 64, "r": sr}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) is None, "the same site r * 1.65 + 10 from the extent + 8: accepted")
    wm.sites = []
    wm.pois = [{"id": "a0", "kind": "stone_circle", "x": rw[0] - 10, "z": Z}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) == "site", "an ancient site 10 past the extent + 8: 'site'")
    wm.pois = []
    wm.lakes = [{"x": rw[0] - 10, "z": Z, "r": 14, "level": 47}]
    wm.rebuild_index()
    check(S.features_reason(sess, X, Z, 0, ext) == "water", "a lake within its radius + 8 of the extent: 'water'")

    class LakeMap(Land):
        pass
    wm = LakeMap()
    wm.G, wm.grid_cell = 128, 16
    cx, cz = int(rw[2]) // 16, int(Z) // 16
    wm.lake_cells = {cz * 128 + cx: 0}
    sess = Sess(wm, [town])
    check(S.features_reason(sess, X, Z, 0, ext) == "water", "a v2 map's lake cell meeting the extent + 8: 'water'")

    # -- two hives --------------------------------------------------------------------------------------------------
    wm, sess = fresh()
    other = {"id": "h9", "x": 1300, "z": 1300, "y": 64, "half": half,
             "extent": list(S.world_rect(1300, 1300, 0, ext))}
    c, cands = site_of(sess, hives=[other])
    gap = max(320.0, half + half + 64)
    check(all(math.hypot(k["x"] - other["x"], k["z"] - other["z"]) >= gap for k in cands),
          "no candidate's centre within max(320, half + half + 64) = %.0f of another hive (%d candidates)" % (gap, len(cands)))
    near = S.world_rect(1300, 1300, 0, ext)
    nx = 1300 + (near[2] - near[0]) + 10                # the second hive's extent 10 past the first's
    check(S.features_reason(sess, nx, 1300, 0, ext, hives=[other]) == "hive", "extents 10 apart: 'hive'")
    check(S.run_iter(S.here_reason2(sess, nx, 1300, Y, 0, ext, cover, hives=[other])) == "hive", "F6 there: refused 'hive'")
    fx = 1300 + (near[2] - near[0]) + 20
    check(S.features_reason(sess, fx, 1300, 0, ext, hives=[other]) is None, "extents 20 apart: accepted")
    v1h = {"id": "h1", "x": 1500, "z": 1300, "y": 64, "bounds": [1470, 1270, 1529, 1329]}
    check(S.rects_gap(S.hive_rect(v1h), (1536, 1270, 1600, 1330)) < 1.0,
          "a v1 hive counts with its skirt (its bounds + 6)")

    # -- F6: edited ground, and acceptance beside a town -----------------------------------------------------------------
    wm, sess = fresh()
    r = S.world_rect(X, Z, 0, ext)
    sess.world.chunks[(int(r[2]) >> 4, int(Z) >> 4)] = Chunk(touched=True)
    check(S.run_iter(S.here_reason2(sess, X, Z, Y, 0, ext, cover)) == "changed", "F6 over a chunk somebody has edited: 'changed'")
    sess.world.chunks.clear()
    sess.world.saved.add((int(r[0]) >> 4, int(Z) >> 4))
    check(S.run_iter(S.here_reason2(sess, X, Z, Y, 0, ext, cover)) == "changed", "F6 over a saved chunk: 'changed'")
    sess.world.saved.clear()
    tx, tz = town["x"] + 110, town["z"]                 # inside the town's spacing for a rolled hive
    keep = max(town["r"] * 1.6 + S.COMPOUND + 30, town["r"] * S.SITE_K + S.SITE_PAD + 8 + S.COMPOUND)
    roll_near = math.hypot(tx - town["x"], tz - town["z"]) < keep
    check(roll_near and S.run_iter(S.here_reason2(sess, tx, tz, 64, 1, ext, cover)) is None,
          "F6 110 blocks from a town (a rolled hive keeps %.0f away): accepted - the admin's choice (%s)"
          % (keep, S.run_iter(S.here_reason2(sess, tx, tz, 64, 1, ext, cover))))
    check(set(S.REASONS) >= {"height", "water", "road", "site", "hive", "cover", "changed"} and
          all(isinstance(v, str) and v for v in S.REASONS.values()), "every refusal has its words for the F6 panel")

    print("%s in %.1fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
