"""The Breeder's settings, on the server (the mirror of tests/breeder_geom_probe.js's server side): the fix for the
two Breeder bugs the server owns.

  * Bug 01 (the male is not detected until removed and re-added): the panel's switch reaches the registry state now.
    _set_tile propagates cfg to st["cfg"] alongside male/female, so a running machine with both people in starts its
    cycle at once - no remove-and-re-add of the man to force a re-register that re-reads the cfg.
  * Bug 02 (settings do not survive a restart): the machine's cfg rides in the registry (breeders.json), so a save and
    reload brings the switch and the sliders back.

    python tests/breeder_cfg_probe.py [seed]
"""
import math
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class FakeWS:
    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)

    def send_text(self, t):
        pass


def join(app, around=3):
    s = app.session
    s.stop()
    ws = FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join"})
    w = s.world
    p = s.player
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.wait_chunk(cx + dx, cz + dz, 30)
    return s, conn, ws


def ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def flat_spot(w, B, nav, x, z, size, avoid=()):
    best = None
    for r in range(0, 60, 3):
        for ang in range(0, 360, 30):
            cx = int(x + math.cos(math.radians(ang)) * r)
            cz = int(z + math.sin(math.radians(ang)) * r)
            hs = []
            ok = True
            for dx in range(-2, size + 2):
                for dz in range(-2, size + 2):
                    h = w.surface_y(cx + dx, cz + dz)
                    if h is None:
                        ok = False
                        break
                    hs.append(h)
                if not ok:
                    break
            if not ok or max(hs) - min(hs) > 2:
                continue
            if any(abs(cx - a) < size + 8 and abs(cz - b) < size + 8 for a, b in avoid):
                continue
            return cx, max(hs) + 1, cz
    return best


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 777
    from sentient.app import App
    from sentient.ai import nav
    from sentient.world import blocks as B
    from sentient.persist import writer
    data = tempfile.mkdtemp(prefix="breedcfg_")
    t0 = time.time()
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "BreedCfg", "seed": seed, "size": 2048})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = join(app)
        p, w, mgr = s.player, s.world, s.npcs
        ticks(s, 200)

        # a patch of open ground for the machine
        houses = [((e["x0"] + e["x1"]) // 2, (e["z0"] + e["z1"]) // 2) for e in s.townreg.by_key.values() if "x0" in e]
        spot = flat_spot(w, B, nav, p.pos[0] + 14, p.pos[2], 4, houses)
        check(spot is not None, "found open ground to build on (%s)" % (spot,))
        x0, y0, z0 = spot
        cell = (x0 + 1, y0, z0 + 1)
        cause = ("player", p.id)
        w.set(cell[0], cell[1], cell[2], B.BREEDER, 0, cause)
        ticks(s, 20)
        bm = s.breeders
        st = bm.machines.get(cell)
        check(st is not None, "the machine registered")
        if st is None:
            return

        # two adults to put in: the nearest man and the nearest woman
        man = next((o for o in sorted(mgr.active.values(), key=lambda o: math.dist(o.pos, p.pos))
                    if o.alive and o.sex == "m" and o.age >= 20 and not o.d.get("party")), None)
        woman = next((o for o in sorted(mgr.active.values(), key=lambda o: math.dist(o.pos, p.pos))
                      if o.alive and o.sex == "f" and o.age >= 20 and not o.d.get("party")), None)
        check(man is not None and woman is not None, "an adult man and woman to put in")
        for o in (man, woman):
            br = mgr.brains[o.id]
            br.finish(mgr, interrupted=True)
        # the man first (the canister), then the woman (the frame) - taken straight into the slots
        tile = bm.tile(cell)
        bm._take(man, cell, tile, "male", p.id)
        bm._take(woman, cell, bm.tile(cell), "female", p.id)
        ticks(s, 20)
        check(st["male"] == man.id and st["female"] == woman.id, "both are in the machine")

        # BUG 01: switch it on. The cfg reaches st["cfg"] through _set_tile, so the cycle begins with no re-register.
        tile = bm.tile(cell)
        nt = bm._bump(tile, cfg={"running": True})
        bm._set_tile(cell, nt)
        check(st["cfg"]["running"] is True, "the switch reaches the registry state (st['cfg'].running) without a re-add")
        # the cycle: idle -> impregnate on the next step
        bm.step(0.05)
        check(st["phase"] == "impregnate", "the machine starts on its own (phase %s)" % st["phase"])

        # BUG 02: the settings survive a save and reload
        s.save()
        writer.flush()
        bm2 = s.breeders
        st2 = bm2.machines.get(cell)
        check(st2 is not None and st2["cfg"]["running"] is True, "the switch survives a save and reload")

        # a slider too: Fertility Time rides the same path
        tile = bm.tile(cell)
        bm._set_tile(cell, bm._bump(tile, cfg={"fertility": 12.5}))
        check(abs(st["cfg"]["fertility"] - 12.5) < 1e-9, "a slider reaches the registry state")
        s.save()
        writer.flush()
        st3 = bm2.machines.get(cell)
        check(st3 is not None and abs(st3["cfg"]["fertility"] - 12.5) < 1e-9, "the slider survives a save and reload")
    finally:
        try:
            app.stop()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)

    print()
    print("%d checks, %d failed, %.1f s" % (len(FAILS) + 0, len(FAILS), time.time() - t0))
    for f in FAILS:
        print("  - " + f)
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
