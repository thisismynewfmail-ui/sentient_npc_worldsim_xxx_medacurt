"""A live world's data for the offline renderer: a v2 hive and a v1 hive founded by the real session, and the start town.
    capture.py <worktree> <out dir> [doctrine] [size]
Writes per place P in (hive2, hive1, town): P.bin (u32 length + SWC1 payload, each chunk), and data.json (registry, plan, levels, hives,
device states, people as the snapshots give them, the player's spawn)."""
import json, math, os, random, shutil, struct, sys, tempfile, time, traceback

def main():
    W, OUT = sys.argv[1], sys.argv[2]
    doc = sys.argv[3] if len(sys.argv) > 3 else "harvest"
    size = sys.argv[4] if len(sys.argv) > 4 else "medium"
    sys.path.insert(0, W); sys.path.insert(0, os.path.join(W, "tests"))
    from sentient.app import App
    from sentient.persist import writer
    os.makedirs(OUT, exist_ok=True)
    ents = {}

    class FakeWS:
        def __init__(self): self.sent = []
        def send_json(self, m): self.sent.append(m)
        def send_text(self, t):
            try: m = json.loads(t)
            except ValueError: return
            if m.get("t") == "ents":
                for e in m.get("list") or m.get("ents") or m.get("e") or []:
                    if isinstance(e, dict) and "id" in e: ents.setdefault(str(e["id"]), {}).update(e)
                self.last_ents = m
                return
            if m.get("t") == "hud": return
            self.sent.append(m)
            if len(self.sent) > 20000: del self.sent[:8000]

    data = tempfile.mkdtemp(prefix="halls_a_")
    t0 = time.time(); app = None
    say = lambda *a: print("%6.1f" % (time.time() - t0), *a, flush=True)
    try:
        app = App(W, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "HallsA", "seed": 4242, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
        say("world", ok, app.job.get("error"))
        s = app.session; s.stop()
        ws = FakeWS(); conn = app.connect(ws); s._handle(conn, {"t": "join", "mature": True})
        H, w, p = s.hollow, s.world, s.player
        p.body.immortal = True
        def load(x, z, r, wait=120):
            cx, cz = int(x) >> 4, int(z) >> 4
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1): w.request(cx + dx, cz + dz)
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1): w.wait_chunk(cx + dx, cz + dz, wait)
        def ticks(n):
            for _ in range(n): s._tick(0.05)
        def dump(name, x0, z0, x1, z1, m):
            keys = [(cx, cz) for cx in range((int(x0) >> 4) - m, (int(x1) >> 4) + m + 1) for cz in range((int(z0) >> 4) - m, (int(z1) >> 4) + m + 1)]
            for k in keys: w.request(*k)
            n = 0
            with open(os.path.join(OUT, name + ".bin"), "wb") as f:
                for k in keys:
                    w.wait_chunk(k[0], k[1], 120)
                    c = w.chunks.get(k)
                    if c is None: continue
                    b = c.to_client(); f.write(struct.pack("<I", len(b))); f.write(b); n += 1
            say("dump", name, n, "chunks")
        load(p.pos[0], p.pos[2], 2); ticks(40)
        spawn = list(p.pos)
        town = min([t for t in s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - spawn[0], t["z"] - spawn[2]))
        dump("town", town["x"] - 40, town["z"] - 40, town["x"] + 40, town["z"] + 40, 1)
        towns = sorted([t for t in s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - spawn[0], t["z"] - spawn[2]))
        h2 = h1 = None
        for i, t in enumerate(towns[:12]):
            h2 = H.found_hive(t, random.Random(11 + i), doc, size)
            if h2 is not None: break
        say("v2", h2 and h2["id"])
        far = sorted(towns, key=lambda t: -math.hypot(t["x"] - h2["x"], t["z"] - h2["z"]))
        for i, t in enumerate(far[:8]):
            h1 = H.found_hive(t, random.Random(40 + i), doc, "large" if size != "small" else size, gen=1)
            if h1 is not None: break
        say("v1", h1 and h1["id"])
        ex = h2.get("extent") or h2.get("bounds")
        plan = H.plan_msg(h2)
        # the player inside: the devices fill and the people come live round the player
        col = next(q for q in plan["wells"] if q["id"] == "column")["box"]
        spots = [[(col[0] + col[3] + 1) / 2 + 6.4, d["y0"] + 0.02, (col[2] + col[5] + 1) / 2] for d in plan["decks"] if d["id"] > 0]
        load(h2["x"], h2["z"], 6)
        p.flying = True
        for sp in spots:
            p.pos[:] = sp if isinstance(p.pos, list) else p.pos
            for k in range(3):
                p.pos[0], p.pos[1], p.pos[2] = sp
                ticks(80)
            say("inside", [round(v, 1) for v in sp], "people sent", len(ents))
        ws.sent.clear()
        s._handle(conn, {"t": "join", "mature": True}); ticks(40)
        dump("hive2", ex[0], ex[1], ex[2], ex[3], 2)
        st2 = [m for m in ws.sent if isinstance(m, dict) and m.get("t") == "hdev_state"]
        lv2 = H._levels_of(h2)
        ex1 = h1.get("extent") or h1.get("bounds")
        load(h1["x"], h1["z"], 6)
        p.pos[0], p.pos[1], p.pos[2] = h1["x"] + 0.5, h1["y"] + 1.0, h1["z"] + 0.5
        ticks(120); ws.sent.clear(); s._handle(conn, {"t": "join", "mature": True}); ticks(40)
        dump("hive1", ex1[0], ex1[1], ex1[2], ex1[3], 2)
        st1 = [m for m in ws.sent if isinstance(m, dict) and m.get("t") == "hdev_state"]
        rooms1 = None
        try: rooms1 = H.plans.get(h1["id"])
        except Exception: pass
        dflt = lambda o: list(o) if isinstance(o, (set, tuple)) else str(o)
        slim = lambda h: {k: v for k, v in h.items() if k in ("id", "name", "x", "y", "z", "rot", "size", "doctrine", "extent", "bounds", "gen", "dead", "seed")}
        json.dump({"registry": app.registry(), "plan": plan, "levels": lv2, "hives": H.hive_list(), "hive2": slim(h2), "hive1": slim(h1),
                   "states2": st2, "states1": st1, "people": ents, "ents_sample": getattr(ws, "last_ents", None), "spawn": spawn, "town": {k: town.get(k) for k in ("id", "name", "x", "z", "y")},
                   "plan1": {k: v for k, v in (rooms1 or {}).items() if k in ("rooms", "w", "d", "anchors")} if isinstance(rooms1, dict) else None},
                  open(os.path.join(OUT, "data.json"), "w"), default=dflt)
        say("states", len(st2), len(st1), "levels", bool(lv2), "people", len(ents))
    except Exception:
        traceback.print_exc()
    finally:
        try:
            if app is not None: app.unload()
        except Exception: traceback.print_exc()
        writer.flush(); shutil.rmtree(data, ignore_errors=True)

if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()
