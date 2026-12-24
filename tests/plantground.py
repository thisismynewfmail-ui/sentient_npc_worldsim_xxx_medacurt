"""A reclamation plant on a field of its own: for tests/test_plant.py, and to look at.

    python3 tests/plantground.py <data dir> [culture] [seconds] [grand]        a world with one in it (its save is called "Plant"; tools/shots.mjs --world Plant opens it)
"""
import math
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))


ARCH = {False: "great_reclaim", True: "reclaim_yard", "grand": "grand_reclaim"}


def blueprint(culture="meridian", yard=False):
    """yard: False the works of a city, True the small one, "grand" a metropolis's."""
    from sentient.build import arch4
    from sentient.build.structures import catalogue as C
    a = C.get(ARCH[yard])
    from sentient.androids.plant import layout as LY, grand as GR
    w, d = GR.GRAND if yard == "grand" else LY.YARD if yard else LY.BIG
    return arch4.build_structure({"kind": a.kind, "arch": a.id, "culture": culture, "tier": 2, "tech": .8, "variant": 0, "seed": 5, "gen": 4, "w": w, "d": d, "floors": 2, "stations": ["recycler_press"],
                                  "store_id": "android_recycler", "headroom": 110})


def stand(s, x, z, culture="meridian", rot=0, y=None, tid=None, start=True, yard=False):
    """One of them, its corner at (x, z), on ground made level for it.  Returns (its entry, its plant)."""
    from sentient.build.blueprint import rotate_meta, rotate_xz
    from sentient.sim.towns import _anchor_world
    from sentient.world import blocks as B
    bp = blueprint(culture, yard)
    w, d = bp.w, bp.d
    W, D = (w, d) if rot % 2 == 0 else (d, w)
    wd = s.world
    pad = 5
    for cx in range((x - pad) >> 4, ((x + W + pad) >> 4) + 1):
        for cz in range((z - pad) >> 4, ((z + D + pad) >> 4) + 1):
            wd.wait_chunk(cx, cz)
    if y is None:
        y = max(wd.surface_y(x + i, z + j) or 0 for i in range(-pad, W + pad, 4) for j in range(-pad, D + pad, 4)) + 1
    dirt, grass = B.bid("dirt"), B.bid("grass")
    for i in range(-pad, W + pad):
        for j in range(-pad, D + pad):
            for yy in range(y - 9, y + 1):
                wd.set(x + i, yy, z + j, grass if yy == y else dirt, 0, None)
            for yy in range(y + 1, y + (14 if yard != "grand" else 40)):
                if wd.get(x + i, yy, z + j):
                    wd.set(x + i, yy, z + j, 0, 0, None)
    for (a, b, c), v in bp.blocks.items():
        bid, meta = (v[0], v[1]) if isinstance(v, tuple) else (v, 0)
        i, j = rotate_xz(a, c, w, d, rot)
        t = bp.tiles.get((a, b, c))
        if t is not None:
            t = dict(t)
            if "f" in t:
                t["f"] = (int(t["f"]) + rot) & 3
        wd.set(x + i, y + b, z + j, bid, rotate_meta(bid, meta, rot), None, **({"tile": t} if t is not None else {}))
    if tid is None:
        t0 = s.townreg.town_at(x, z) or min(s.towns, key=lambda t: math.hypot(t["x"] - x, t["z"] - z))
        tid = t0["id"]
    key = "%s:%d" % (tid, 9000 + sum(1 for k in s.townreg.by_key if ":9" in k))
    e = {"key": key, "kind": "factory", "store": "android_recycler", "arch": ARCH[yard], "label": "Reclamation Works", "name": "The Reclamation Works", "district": "industrial", "tier": 2, "rot": rot, "x0": x, "z0": z,
         "x1": x + W - 1, "z1": z + D - 1, "y": y, "status": "built", "owner": None, "residents": [], "beauty": 0.4, "value": 9000.0, "floors": 2, "beds": 0, "units": None, "owner_family": None,
         "anchors": [_anchor_world(a, x, y, z, rot, w, d) for a in bp.anchors], "rooms": []}
    for r in bp.rooms:
        a0, b0 = rotate_xz(r["x0"], r["z0"], w, d, rot)
        a1, b1 = rotate_xz(r["x1"], r["z1"], w, d, rot)
        e["rooms"].append({"n": r["name"], "x0": x + min(a0, a1), "z0": z + min(b0, b1), "x1": x + max(a0, a1), "z1": z + max(b0, b1), "y": y + r["y"], "priv": r["privacy"], "unit": r.get("unit")})
    door = [a for a in e["anchors"] if a["k"] == "door" and a.get("main")]
    if door:
        e["door"], e["outside"] = door[0]["p"], door[0].get("o")
    s.townreg.add_entry(tid, e)
    m = s.androids
    m.towns.setdefault(tid, {"n": 0, "t": 0.0})
    if start:
        from sentient.androids import populate
        T = populate.Town(m, s.town_by_id[tid])
        T.racks(e, "scrap", 0.86)
        m.plants.start(e)
    for ch in list(wd.chunks.values()):
        if x - 16 <= ch.cx * 16 <= x + W + 16 and z - 16 <= ch.cz * 16 <= z + D + 16:
            m.works.on_chunk(ch)
            m.plants.on_chunk(ch)
    return e, m.plants.of(e)


def meadow(s, W=70, D=64, far=(150, 200, 260, 330)):
    """Somewhere near the player with room for it: (x, z) of its corner."""
    p = s.player.pos
    best = None
    for r in far:
        for k in range(16):
            x, z = int(p[0] + math.sin(k * math.tau / 16) * r) - W // 2, int(p[2] + math.cos(k * math.tau / 16) * r) - D // 2
            if not (60 < x < s.wm.size - W - 60 and 60 < z < s.wm.size - D - 60):
                continue
            hs = []
            for i in range(0, W, 10):
                for j in range(0, D, 10):
                    h, _, info = s.wm.column(x + i, z + j)
                    hs.append(h if not (info or {}).get("water") else h - 40)
            near = min((max(e["x0"] - x - W, x - e["x1"], e["z0"] - z - D, z - e["z1"], 0) for e in s.townreg.by_key.values() if e.get("x0") is not None and abs(e["x0"] - x) < 400 and abs(e["z0"] - z) < 400), default=99)
            v = (max(hs) - min(hs)) * 2.0 - min(near, 30) + r * 0.02
            if best is None or v < best[0]:
                best = (v, x, z)
    return best[1], best[2]


def world(data, seed=99, size=2048):
    """(the app, a session): a world of its own, or a copy of the one SENTIENT_TEST_WORLD names."""
    from sentient.app import App
    from sentient.sim import session as S
    app = App(ROOT, data)
    app.settings["llm"]["endpoint"] = "http://127.0.0.1:9/v1"
    app.llm.configure()
    d = os.path.join(data, "saves", "Plant")
    ready = os.environ.get("SENTIENT_TEST_WORLD")
    if ready and os.path.isdir(ready):
        shutil.copytree(ready, d, dirs_exist_ok=True)
        return app, S.load_session(app, d, lambda l, f: None)
    os.makedirs(d, exist_ok=True)
    return app, S.create_session(app, d, "Plant", seed, size, {"start": "city", "party": False}, lambda l, f: None)


def main(data, culture="meridian", secs=240.0, yard=False):
    """A save with one in it, at work: what is on its belts after `secs` of its time.  Says where its machines are, for tools/shots.mjs."""
    import json
    import time
    import test_androids as T
    app, s = world(data)
    s.meta["name"] = "Plant"
    h = T.Harness(data, s)
    x, z = meadow(s) if yard != "grand" else meadow(s, 114, 102)
    h.goto([x + 30, 100, z + 30], 4 if yard != "grand" else 5)
    e, p = stand(s, x, z, culture, yard=yard)
    at = p.pl.p(14.5, 0, 6.5) if yard != "grand" else p.pl.p(52.5, 0, 7.5)
    s.player.pos, s.player.gamemode = [at[0], at[1] + .1, at[2]], "creative"
    from sentient.androids import maker as MK, parts as P
    from sentient.items import items as I
    m, pl = s.androids, s.player
    town = s.town_by_id[e["key"].split(":")[0]]
    for k, (cls, form) in enumerate((("nandroid", None), ("basic", None), ("fembot", "head"), ("labor", None))):       # (somebody left here before, so there are stubs)
        d = m.create(cls, k + 1, town=town, role="shop" if form else "maid", pos=list(pl.pos), own=pl.id, **({"form": form} if form else {}))
        q = m.bring(d["id"])
        p.hand_in(aid=q.id, by=pl.id)
    t0, n = time.time(), 0
    while n * 0.1 < secs and time.time() - t0 < 50:
        s.clock.t += 0.1
        s.androids.plants.step(0.1)
        h.sent.clear()
        n += 1
    for k, cls in enumerate(("nandroid", "fembot")):                                      # (... and two who came along today, a head in the hand, parts, metal)
        d = m.create(cls, k + 4, town=town, role="maid", pos=[pl.pos[0] + 1.5 - 3 * k, pl.pos[1], pl.pos[2]], own=pl.id)
        q = m.bring(d["id"])
        m.stand(q, [pl.pos[0] + 1.5 - 3 * k, pl.pos[1], pl.pos[2]])
    for slot in ("l_arm", "r_leg", "torso"):
        pl.inv.add(P.item(MK.loose_part(m.rng, slot)))
    pl.inv.add(I.make("scrap_metal", 14))
    pl.wallet = 900.0
    O = p.pl.p(0, 0, 0)
    print(json.dumps({"key": p.key, "corner": [round(v, 2) for v in O], "box": [e["x0"], e["y"], e["z0"], e["x1"], e["z1"]], "cargo": len(p.c)}))
    s.save()
    T.leave(0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "meridian", float(sys.argv[3]) if len(sys.argv) > 3 else 240.0, sys.argv[4] if len(sys.argv) > 4 else False)
