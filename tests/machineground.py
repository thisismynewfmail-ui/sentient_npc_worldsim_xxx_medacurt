"""A hall with every machine there is in it, and somebody in each: to walk along and press every button of (tools and by hand; test_devices.py uses it too).

    python3 tests/machineground.py <data dir> [kind,kind,...]        a save called "Machines"; prints where each of them stands
                                                                    (no more than 48 people are ever awake at once: to try them out, a dozen or two at a time)
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
STATIONS = ("recycler_press", "assembly_cradle", "android_desk")


def hall(s, h, m, kinds=None, row=12, gap=3, y0=None):
    """Rows of them, facing down the hall.  {kind: (x, y, z, id of who is in it)}"""
    from sentient.androids import machines as MC
    from sentient.world import blocks as B
    w, pl = s.world, s.player
    kinds = list(kinds or [k for k in MC.ORDER if k in MC.BLOCK]) + ([k for k in STATIONS] if kinds is None else [])
    n = (len(kinds) + row - 1) // row
    x0, z0 = int(pl.pos[0]) - row * gap // 2, int(pl.pos[2]) - n * 5 // 2
    y = y0 or int(pl.pos[1]) + 24
    plate, wall, lamp = B.bid("metal_plate"), B.bid("riveted_steel") if "riveted_steel" in B.BY_NAME else B.bid("metal_plate"), B.bid("lantern")
    edits = []
    for i in range(-2, row * gap + 2):
        for j in range(-3, n * 5 + 3):
            edits.append((x0 + i, y, z0 + j, plate, 0, None))
            if (j + 3) % 5 == 0 and 0 <= i < row * gap and j > 0:
                for k in range(1, 4):
                    edits.append((x0 + i, y + k, z0 + j, wall, 0, None))
            if i % 6 == 2 and j % 5 == 4:
                edits.append((x0 + i, y + 4, z0 + j, lamp, 0, None))
    for e in edits:
        w.set(*e[:5], tile=e[5])
    out = {}
    classes = ["nandroid", "fembot", "basic", "labor", "nandroid", "fembot"]
    for q, kind in enumerate(kinds):
        c = (x0 + 1 + (q % row) * gap, y + 1, z0 + (q // row) * 5 + 1)
        if kind in STATIONS:
            w.set(*c, B.bid(kind), 0, None)
            out[kind] = (*c, None)
            continue
        w.set(*c, MC.BLOCK[kind], 0, None, tile=MC.tile(kind, 0, pl.id))
        d = m.create(classes[q % 6], q % 11, town=s.towns[0] if s.towns else None, role="shop", pos=[c[0] + .5, c[1], c[2] + .5], own=pl.id, form="head")
        o = m.bring(d["id"])
        why = m.mount(o, c, by=pl.id, willing=True) if o is not None else "nobody"
        out[kind] = (*c, o.id if o is not None else None)
        if why:
            print("  %s: %s" % (kind, why), file=sys.stderr)
    return out


def main(data, kinds=None):
    import test_androids as T
    from sentient.items import items as I
    app, s = T.make_world(data)
    s.meta["name"] = "Machines"
    h = T.Harness(data, s)
    h.goto(s.player.pos, 2)
    out = hall(s, h, h.m, kinds, row=6 if kinds else 12)
    pl = s.player
    k = out.get("head_copy") or next(iter(out.values()))
    pl.pos, pl.gamemode, pl.wallet = [k[0] + .5, k[1], k[2] - 2.0], "creative", 5000.0
    s.clock.t = ((s.clock.day + 11 / 24.0) - .25) * 1200.0
    now = h.mgr.now()
    for _, _, _, aid in out.values():
        n = h.mgr.active.get(aid) if aid else None
        if n is None:
            continue
        for i, (t, v) in enumerate((("the garden, and somebody singing", 0.9), ("the day the lights went out", -0.8), ("a hand on my shoulder", 0.7), ("they let me choose the curtains", 0.8))):
            n.mind.remember(now - 90000 + i * 100, "home", t, None, None, v, 0.9, tags=["android"])
    for q in (I.make("persona_lattice", 8), I.make("apple", 9), I.make("scrap_metal", 20), I.make("wire", 12), I.make("cloth", 12)):
        pl.inv.add(q)
    print(json.dumps({k: v for k, v in out.items()}))
    s.save()
    from sentient.persist import writer
    writer.flush()                                                # (chunks go to disk on a thread of their own)
    T.leave(0)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2].split(",") if len(sys.argv) > 2 else None)
