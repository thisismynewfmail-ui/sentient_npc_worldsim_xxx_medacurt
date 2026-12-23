"""world_var.py <root> [world seed]: one hive per size, each a layout variant that is not 0, alive in a headless world: tests/test_hollow.py's own
v2_world (the decks stamped, routed, walked, lived in, escaped from, activated by deck) on every one of them, after a save and a reload."""
def main():
    import json, math, os, random, shutil, sys, tempfile, time, traceback
    root = sys.argv[1]
    sys.path.insert(0, os.path.join(root, "tests")); sys.path.insert(0, root)
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 4242
    import test_hollow as TH
    from sentient.app import App
    from sentient.ai import nav, routes as R
    from sentient.core import errors
    from sentient.world import blocks as B
    from sentient.persist import writer
    from sentient.hollow import hive_gen2 as G2, site as SITE
    from sentient.hollow.hive2 import variants as VR
    assert G2.__file__.startswith(root), G2.__file__
    check = TH.check
    t0 = time.time()
    data = tempfile.mkdtemp(prefix="hollow_var_")
    try:
        app = App(root, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.new_world({"name": "HollowVar", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s, conn, ws = TH.join(app, around=2)
        H = s.hollow
        for i in range(2400):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and not H.jobs and i > 60:
                break
        def var(hid):
            return (H.plans.get(hid) or {}).get("variant")
        print("     the roll's hives: %s  (%.0f s)" % ({k: (v["size"], v["doctrine"], var(k), v["seed"]) for k, v in H.hives.items()}, time.time() - t0)); sys.stdout.flush()
        pick = {}
        for k, h in sorted(H.hives.items()):
            if var(k) and h["size"] not in pick:
                pick[h["size"]] = k
        for size in ("small", "medium", "large"):
            for _try in range(4):
                if size in pick:
                    break
                import types
                from sentient.core.rng import hash64
                nxt = int(hash64(s.seed, "hive", "h%d" % H.next_id["hive"]) % 2000000000)
                real = G2.build_meta_and_cover(nxt, "harvest", size)       # (the very hive that will be founded: its variant)
                spot = TH.f6_spot(s, H, s.player, R.landmap(s.wm), types.SimpleNamespace(build_meta_and_cover=lambda *a_, **k_: real), SITE)
                if spot is None:
                    print("     no quiet spot left for a %s hive" % size); break
                town = min(s.towns, key=lambda t: math.hypot(t["x"] - spot[1], t["z"] - spot[2]))
                h = H.found_hive(town, random.Random(5 + _try), "harvest", size, at=(spot[1], spot[2]), why="admin")
                print("     %s at %s: %s" % (size, spot, h and (h["id"], h["doctrine"], var(h["id"]), h["seed"]) or H.refused)); sys.stdout.flush()
                if h is not None and var(h["id"]):
                    pick[size] = h["id"]
        check(set(pick) == {"small", "medium", "large"}, "a hive of every size that is a layout variant: %s" % {
            k: (v, var(v), "%s/%s" % (VR.TABLE[var(v)].d2, VR.TABLE[var(v)].d3), H.hives[v]["doctrine"]) for k, v in pick.items()})
        check(all(var(k) == G2.variant_of(h["seed"]) for k, h in H.hives.items()), "every hive is the variant its seed says")
        name = s.meta["name"]
        vs = {k: var(k) for k in H.hives}
        digs = {k: TH.writes_digest(H.stamper.hives[k]) for k in H.hives}
        app.unload(); app.load_world(name)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.1)
        s, conn, ws = TH.join(app, around=2)
        H = s.hollow
        TH.until(s, 2400, lambda: not getattr(H, "restoring", None), every=1)
        check({k: var(k) for k in H.hives} == vs and {k: TH.writes_digest(H.stamper.hives[k]) for k in H.hives} == digs,
              "after a save and a reload every hive is the variant it was, its writes the same (%s)" % vs)
        s.player.body.immortal = True
        for size in ("small", "medium", "large"):
            if size not in pick:
                continue
            h = H.hives[pick[size]]
            t1 = time.time()
            print("\n== %s %s %s: variant %d %s/%s" % (size, h["id"], h["doctrine"], var(h["id"]), VR.TABLE[var(h["id"])].d2, VR.TABLE[var(h["id"])].d3)); sys.stdout.flush()
            p = s.player
            p.pos = [h["x"] + 0.5, h["y"] + 1.0, h["z"] + 0.5]
            TH.load_round(s, h["x"], h["z"], r=5)
            TH.ticks(s, 300)
            blocks = sum(1 for d in h["devices"].values() if s.world.get(*d["a"]) == B.HOLLOW_DEVICE.get(d["kind"]))
            check(blocks == len(h["devices"]), "every device's anchor block is in the world (%d of %d)" % (blocks, len(h["devices"])))
            shown = sum(1 for d in h["devices"].values() for t in [s.world.get_tile(*d["a"])]
                        if t and t.get("type") == "hdev" and t.get("dev") == d["id"] and t.get("occ") == d["occ"])
            check(shown == len(h["devices"]), "every device's tile shows who is in it (%d of %d)" % (shown, len(h["devices"])))
            try:
                TH.v2_world(s, conn, ws, h, B, nav)
            except Exception as e:
                traceback.print_exc()
                check(False, "no exception (%s)" % e)
            print("     (%s: %.0f s)" % (size, time.time() - t1)); sys.stdout.flush()
    except Exception as e:
        traceback.print_exc()
        check(False, "no exception (%s)" % e)
    finally:
        try:
            app.unload()
        except Exception:
            pass
        writer.flush()
        log = os.path.join(data, "errors.log")
        errs = open(log).read() if os.path.exists(log) else ""
        he = [b for b in errs.split("\n[") if "hollow" in b.lower()]
        check(not he, "no Hollow errors in the log (%d)%s" % (len(he), ("\n" + he[0][:1500]) if he else ""))
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not TH.FAILS else "%d FAILED" % len(TH.FAILS), time.time() - t0))
    sys.exit(1 if TH.FAILS else 0)

if __name__ == "__main__":
    main()
