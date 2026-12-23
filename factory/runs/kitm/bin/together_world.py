"""together_world.py <out.json> eco|tick [sizes] [doctrines] [days] - run inside the trial tree, in a real world: hives of generator 2 founded, crewed and
filled by the game itself.  eco: nobody near, beats of 20 clock s, over 6 game days.  tick: the session's own ticks with the player inside a large hive, then
with two more large hives near."""
import sys, os, json, time, collections, random, statistics, shutil, tempfile, traceback
sys.path[:0] = [os.getcwd() + "/tests", os.getcwd()]


def main():
    import test_hollow_growth as G
    from sentient.app import App
    from sentient.core import errors
    from sentient.hollow import devices as D, economy as ECO, kindspec as K, beat2, background as BG
    out, mode = sys.argv[1], sys.argv[2]
    sizes = sys.argv[3].split(",") if len(sys.argv) > 3 else ["small", "medium", "large"]
    docs = sys.argv[4].split(",") if len(sys.argv) > 4 else list(K.DOCTRINES)
    days = float(sys.argv[5]) if len(sys.argv) > 5 else 6.0
    res = json.load(open(out)) if os.path.exists(out) else {}
    data = tempfile.mkdtemp(prefix="kitm_together_")
    app = None
    CPU = time.thread_time
    try:
        app = App(G.ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        app.new_world({"name": "Together", "seed": 777, "size": int(os.environ.get("WSIZE", "4096")), "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
        s = app.session; s.stop()
        ws = G.FakeWS(); conn = app.connect(ws); s._handle(conn, {"t": "join", "mature": True})
        G.load_round(s, s.player.pos[0], s.player.pos[2], 2); s.player.body.immortal = True; G.ticks(s, 40)
        H = s.hollow
        def found(doc, size, seed):
            for sd in range(seed, seed + 60, 10):
                h = found1(doc, size, sd)
                if h is not None: return h
        def found1(doc, size, seed):
            t = time.time(); h = G.found_v2(s, H, doc, size, seed)
            print("founded", size, doc, h and h["id"], h and len(h["devices"]), h and len(h["captives"]), H.refused, "%.0f s" % (time.time() - t), flush=True); return h
        if mode == "eco":
            for size in sizes:
                for doc in docs:
                    h = found(doc, size, 7 + len(res))
                    if h is None: continue
                    e0 = collections.Counter({str(k): v for k, v in (errors.counts() or {}).items()}) if isinstance(errors.counts(), dict) else errors.counts()
                    res["%s/%s" % (size, doc)] = eco(H, h, days, s, BG, ECO, D, K, beat2, CPU)
                    res["%s/%s" % (size, doc)]["errors"] = str(errors.counts())[:600]
                    json.dump(res, open(out, "w"), default=str)
                    H.hives.pop(h["id"], None)
        else:
            tick(G, H, s, conn, ws, found, res, D, K, CPU, H.plan_msg)
            json.dump(res, open(out, "w"), default=str)
        print("errors", errors.counts())
    except Exception:
        traceback.print_exc()
    finally:
        try: app and app.unload()
        except Exception: traceback.print_exc()
        shutil.rmtree(data, ignore_errors=True)


def eco(H, hive, days, s, BG, ECO, D, K, beat2, CPU):
    dev0 = hive["devices"]
    slots, n_dev = collections.Counter(), collections.Counter(d["kind"] for d in dev0.values())
    for d in dev0.values(): slots[d["kind"]] += d["slots"] if D.KINDS[d["kind"]].holds else 0
    staffed, seen, cpu = collections.Counter(), collections.defaultdict(set), []
    lines, stocks, bands, lum, pop, worked, day_staff = [], [], [], [], [], collections.Counter(), []
    x0, z0, x1, z1 = hive["bounds"]
    s.player.pos = [x1 + 900.0 if x1 < 0 else x0 - 900.0, 90.0, z0]
    women0 = list(hive["captives"])
    t0 = s.clock.t; beats = 0; whs = []; dstaff = collections.Counter()
    rel = collections.Counter(); dv = H.devices; o_rel = dv.release_record; o_r = dv.release
    def rr(nid, why, *a, **kw):
        ah = ((s.npcs.index.get(nid) or {}).get("taken") or {}).get("dev"); kd = (hive["devices"].get(ah) or {}).get("kind")
        r = o_rel(nid, why, *a, **kw)
        if ((s.npcs.index.get(nid) or {}).get("taken") or {}).get("stage") == "loose": rel["%s/%s" % (why, kd)] += 1
        return r
    dv.release_record = rr
    catch = os.environ.get("CATCH") == "1"; caught = 0; dem = collections.Counter()
    for d in dev0.values():
        try: sp = ECO.row(d["kind"]); dem[d["kind"]] += sp["idle"] if sp["needs_power"] else 0
        except Exception: pass
    use = collections.Counter()
    while s.clock.t - t0 < days * K.GAME_DAY - 1e-6:
        s.clock.t += 20.0; s.tick_n = getattr(s, "tick_n", 0) + 400
        c = CPU(); beat2.run(H, hive, 20.0, s.clock.t); cpu.append(1000 * (CPU() - c)); beats += 1
        if catch:                                       # (an experiment: what if the hive's Keepers caught the loose out of the world as they do in it)
            for nid in list(hive["captives"]):
                sm = s.npcs.index.get(nid) or {}; tk = sm.get("taken") or {}
                if tk.get("stage") == "loose" and sm.get("alive", True):
                    pens = [p for p in hive["pens"]]
                    if pens: H.pen_put_record(hive, min(pens, key=lambda p: len(p.get("occ") or ())), nid); caught += 1
        for d in hive["devices"].values():
            n = sum(1 for o in d["occ"] if o)
            if n: use[d["kind"]] += n
        for d in list(hive["devices"].values()):
            for o in d["occ"]:
                if o: staffed[d["kind"]] += 1; dstaff[d["kind"]] += 1; seen[d["kind"]].add(o)
            if d.get("on") or (d.get("st") or {}).get("on"): worked[d["kind"]] += 1
        wh = collections.Counter()
        for nid in hive["captives"]:
            tk = (s.npcs.index.get(nid) or {}).get("taken") or {}
            wh["dev" if tk.get("dev") else tk.get("stage") or "?"] += 1
        whs.append(dict(wh))
        if beats % 15 == 0:
            e = hive["eco"]
            f = lambda v: round(v, 3) if isinstance(v, (int, float)) else [round(x, 3) for x in (v.values() if isinstance(v, dict) else v) if isinstance(x, (int, float))]
            lines.append({k: f(v) for k, v in e["line"].items()}); stocks.append({k: round(v, 2) for k, v in e["stock"].items() if isinstance(v, (int, float))})
            bands.append(list(e["power"]["band"])); lum.append(round(ECO.lumen_total(hive), 1)); pop.append(len(hive["captives"]))
        if beats % 60 == 0: day_staff.append(dict(dstaff)); dstaff.clear()
    dv.release_record = o_rel
    power = {k: [round(dem[k], 4), round((ECO.row(k)['draw'] if ECO.row(k)['needs_power'] else 0) * use[k] / beats, 4)] for k in n_dev}
    made = collections.Counter()
    for d in hive["devices"].values():
        o = d.get("out")
        for r, v in (o.items() if isinstance(o, dict) else ()):
            v = v.get("n", v.get("made")) if isinstance(v, dict) else v
            if isinstance(v, (int, float)): made["%s.%s" % (d["kind"], r)] += v
    ex = next((d for d in hive["devices"].values() if d.get("out")), None)
    where = collections.Counter()
    for nid in hive["captives"]:
        tk = (s.npcs.index.get(nid) or {}).get("taken") or {}
        where["dev" if tk.get("dev") else tk.get("stage") or "?"] += 1
    loose = [n for n in hive["captives"] if not ((s.npcs.index.get(n) or {}).get("taken") or {}).get("dev") and ((s.npcs.index.get(n) or {}).get("taken") or {}).get("stage") == "loose"][:4]
    loose = [[n, (s.npcs.index[n].get("taken") or {}), s.npcs.index[n].get("med"), s.npcs.index[n].get("failing"), s.npcs.index[n].get("loc"), [o for o in hive.get("orders") or () if o.get("id") == n], [m for m in (hive["eco"].get("moves") or ()) if n in str(m)][:3]] for n in loose]
    cpu.sort()
    return dict(released=dict(rel), caught=caught, power_kind=power, devices=len(dev0), kinds=len(n_dev), women=[len(women0), len(hive["captives"])], beats=beats, cpu=[round(statistics.mean(cpu), 2), round(cpu[len(cpu) // 2], 2), round(cpu[int(len(cpu) * .95)], 2), round(cpu[-1], 2)],
                n_dev=dict(n_dev), slots=dict(slots), staff={k: round(staffed[k] / beats / slots[k], 3) for k in slots if slots[k]}, seen={k: len(v) for k, v in seen.items()}, day_staff=day_staff,
                on={k: round(v / beats / n_dev[k], 2) for k, v in worked.items() if n_dev[k]}, lines=lines, stocks=stocks, bands=bands, lumen=lum, pop=pop, made=dict(made), out_ex=str(ex and ex["out"])[:300], where=dict(where), whs=whs[::15], stats=hive.get("stats"),
                broken=collections.Counter(d["kind"] for d in hive["devices"].values() if d.get("broken")), grown=hive.get("grown"), ecostats=hive["eco"].get("stats"),
                loose=str(loose)[:3000], dead=[n for n in women0 if not (s.npcs.index.get(n) or {}).get("alive", True)])


def tick(G, H, s, conn, ws, found, res, D, K, CPU, plan_msg):
    import gc
    a = found("labor", "large", 7)
    msg = json.dumps(plan_msg(a), separators=(",", ":"), default=str)
    tiles = {}
    for d in a["devices"].values():
        n = len(json.dumps(H.devices.tile(a, d), separators=(",", ":"), default=str)); q = tiles.setdefault(d["kind"], [0, 0, 0]); q[0] += 1; q[1] += n; q[2] = max(q[2], n)
    res["plan_bytes"], res["tile_bytes"] = len(msg), {k: [n, round(t / n), m] for k, (n, t, m) in tiles.items()}
    print("plan", len(msg), "tiles", sum(t for n, t, m in tiles.values()), flush=True)
    x0, z0, x1, z1 = a["bounds"]
    decks = collections.defaultdict(list)
    for d in a["devices"].values(): decks[d.get("deck", 1)].append(d)
    def measure(name, n=1200):
        ms = []
        for i in range(n):
            c = CPU(); s._tick(0.05); ms.append(1000 * (CPU() - c))
            if i % 40 == 0: time.sleep(0.01)
        q = sorted(ms); r = dict(n=n, mean=round(sum(q) / n, 2), p50=round(q[n // 2], 2), p95=round(q[int(n * .95)], 2), p99=round(q[int(n * .99)], 2), max=round(q[-1], 2), over50=sum(x > 50 for x in q), active=len(s.npcs.active))
        res.setdefault("tick", {})[name] = r; print(name, r, flush=True)
    G.ticks(s, 200); measure("before, by the start town (no hive near)", 600)
    for dk in sorted(decks):
        dv = min(decks[dk], key=lambda d: (d["a"][0] - (x0 + x1) / 2) ** 2 + (d["a"][2] - (z0 + z1) / 2) ** 2)
        st = dv.get("stand") or dv["a"]
        s.player.pos = [st[0] + 0.5, st[1] + 0.1, st[2] + 0.5]; G.load_round(s, st[0], st[2], 5); G.ticks(s, 400)
        measure("inside a large hive, deck %s" % dk)
    from sentient.hollow import background as BG
    b = found("harvest", "large", 8); c = found("choir", "large", 9)
    for h, off in ((b, 420), (c, -420)):
        if h: print(h["id"], "at", h["x"] - a["x"], h["z"] - a["z"], BG.tier(H, h))
    measure("the same, three large hives in the world (deck 3)")
    res["tiers"] = [BG.tier(H, h) for h in (a, b, c) if h]
    # the session's costs by function
    import cProfile, pstats, io
    pr = cProfile.Profile(); pr.enable(); G.ticks(s, 400); pr.disable()
    o = io.StringIO(); pstats.Stats(pr, stream=o).sort_stats("cumulative").print_stats(45); print(o.getvalue()[:6500])


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    main()
