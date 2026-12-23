"""A real session: a small labour hive with its Somnarium; four held women in its beds; six real minutes near them, then a day far away."""
import os, random, shutil, sys, tempfile, time, traceback
sys.dont_write_bytecode = True
ROOT = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d2-somnarium"; sys.path[:0] = [ROOT, ROOT + "/tests"]
import test_hollow_growth as TG
def main():
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    data = tempfile.mkdtemp(prefix="som_", dir="/tmp/claude-0/s/700943689241/scratchpad/factory/out/d2-somnarium/x"); app = None; t0 = time.time(); bad = 0
    def check(ok, w):
        nonlocal bad; bad += not ok; print(("ok   " if ok else "FAIL ") + w, flush=True); return ok
    try:
        app = App(ROOT, data); app.settings["llm"]["enabled"] = False; app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Som", "seed": 4242, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
        s = app.session; s.stop(); ws = TG.FakeWS(); conn = app.connect(ws); s._handle(conn, {"t": "join", "mature": True}); H = s.hollow
        TG.load_round(s, s.player.pos[0], s.player.pos[2], 2); s.player.body.immortal = True; TG.ticks(s, 40)
        h = TG.found_v2(s, H, "labor", "medium", 11)
        if h is None: print("      errors", errors.counts(), H.refused, [str(x)[-900:] for x in list(getattr(errors, "recent", lambda: [])())[-3:]], [t.get("name") for t in s.towns][:5])
        if not check(h is not None, "a v2 hive (%.0f s)" % (time.time() - t0)): return bad
        soms = [x for x in h["devices"].values() if x["kind"] == "somnarium"] if isinstance(h["devices"], dict) else [x for x in h["devices"] if x["kind"] == "somnarium"]
        if not check(bool(soms), "it has a Somnarium (%d)" % len(soms)): return bad
        dev = soms[0]; a = dev["a"]
        print("     ", dev["id"], a, dev["f"], dev.get("stand"), dev["g"])
        TG.load_round(s, a[0], a[2], 2); st = dev.get("stand") or a
        s.player.pos = [st[0] + 0.5, st[1] + 0.05, st[2] + 0.5]; s.player.god = True
        TG.ticks(s, 60)
        held = [n for n in s.npcs.active.values() if n.d.get("ahold") and str(getattr(n, "sex", ""))[:1].lower() == "f"]
        if not [x for x in dev["occ"] if x]:
            pool = [nid for nid, sm in s.npcs.index.items() if (sm.get("taken") or {}).get("hive") == h["id"]] if hasattr(s.npcs, "index") else []
            print("      held of the hive:", len(pool))
            for i, nid in enumerate(pool):
                if all(dev["occ"]): break
                why = H.devices.put_record(nid, dev["id"], None, None) if nid not in s.npcs.active else H.devices.put(s.npcs.active[nid], dev["id"])
                if why: print("      refused", nid, why)
        check(sum(1 for x in dev["occ"] if x) == 4, "four lie in it %s" % dev["occ"])
        seen = set(); modes = set(); t1 = time.time()
        print("      SHIFT", (h.get("eco") or {}).get("shift"))
        for i in range(90):
            TG.ticks(s, 20)
            seen.add(dev["st"]["stage"])
            for nid in dev["occ"]:
                n = s.npcs.active.get(nid)
                if n is not None: modes.add((n.d.get("ahold") or {}).get("m"))
        print("      stages", sorted(seen), "modes", modes, "clock", round(dev["st"]["sh"], 3), "in %.0f s" % (time.time() - t1))
        check(any(set(x) & set("123") for x in seen), "they fall asleep in the real loop")
        check(bool(modes & {"doze", "dream"}), "and are shown asleep")
        occ0 = list(dev["occ"])
        import traceback as _tb
        for nm in ("release", "release_record", "give_back"):
            if hasattr(H.devices, nm):
                def mk(o, nm):
                    def w(*a, **k):
                        print("      " + nm, [str(x)[:60] for x in a], k, " < ".join("%s:%d" % (f.name, f.lineno) for f in reversed(_tb.extract_stack(limit=9)[:-1]))); return o(*a, **k)
                    return w
                setattr(H.devices, nm, mk(getattr(H.devices, nm), nm))
        for n in [s.npcs.active.get(x) for x in occ0]:
            if n is not None: print("      ", n.id, [round(v, 2) for v in n.pos], (n.d.get("ahold") or {}).get("m"), "energy %.2f" % n.body.energy)
        s.player.pos = [a[0] + 400.5, 90.0, a[2] + 400.5]; TG.load_round(s, s.player.pos[0], s.player.pos[2], 1)
        for i in range(40):
            s.clock.t += 30.0; TG.ticks(s, 4)
            if i % 4 == 0: print('       day', round(s.clock.t), {k:v for k,v in h.items() if isinstance(v,(int,float,str,bool)) }, len(h['devices']), [str(e)[:160] for e in (h.get('log') or [])][-3:], dev['occ'], [ (o.get('id'),o.get('to')) for o in h.get('orders') or ()][:6])
        W=lambda: [(x,[(d["id"],d["kind"]) for d in (h["devices"].values() if isinstance(h["devices"], dict) else h["devices"]) if x in (d.get("occ") or ())], x in s.npcs.index, (s.npcs.index.get(x) or {}).get("taken")) for x in occ0]
        print("      where", W())
        from collections import Counter
        hist=[]
        for i in range(0):
            s.clock.t += 30.0; TG.ticks(s, 4)
            if i%16==0: hist.append((sum(1 for q in soms for o in q["occ"] if o), {k:[len(g) for g in v] for k,v in ((h.get("eco") or {}).get("shift",{}).get("roster") or {}).items()}, [q["proc"].get("due") for q in soms]))
        print("      four days more:", hist); print("      where", W())
        print("      a day later:", dev["occ"], dev["st"], (h.get("eco") or {}).get("shift"))
        check(not errors.counts(), "no error (%s)" % (errors.counts(),))
    except Exception:
        traceback.print_exc(); bad += 1
    finally:
        try: app.unload()
        except Exception: traceback.print_exc()
        writer.flush(); shutil.rmtree(data, ignore_errors=True)
    print("%d failed, %.0f s" % (bad, time.time() - t0)); return 1 if bad else 0
if __name__ == "__main__":
    import multiprocessing; multiprocessing.freeze_support(); sys.exit(main())
