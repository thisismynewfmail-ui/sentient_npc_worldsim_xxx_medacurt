"""P3: the M0 save (tests/data/save_v1) loaded with this tree: after 10 s with the player at the gate, which held women's
places carry a look (dev['looks'], state()['lk']) and an index cache (sm['hl'])?  In the world and out of it.  And the
session ends set on the first touch (end_t) - for whom, how far ahead."""
import functools, json, os, shutil, sys, time, tempfile
print = functools.partial(print, flush=True)
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_saves as T
from sentient.app import App
from sentient.hollow import devices as D

def main():
    data = tempfile.mkdtemp(prefix="p3_")
    shutil.copytree(T.FIXTURE, os.path.join(data, "saves", T.WORLD))
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app.load_world(T.WORLD)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    print("load:", app.job.get("error") or "done")
    s, conn, ws = T.join(app)
    H = s.hollow
    mgr = s.npcs
    t0 = s.clock.t
    for _ in range(200):
        s._tick(0.05)
    rows = []
    for h in H.hives.values():
        for d in h["devices"].values():
            st = H.devices.state(h, d)
            for i, nid in enumerate(d.get("occ") or ()):
                if not nid:
                    continue
                sm = mgr.index.get(nid) or {}
                n = mgr.active.get(nid)
                ah = (n.d.get("ahold") if n is not None else (mgr.load_record(nid) or {}).get("ahold")) or {}
                rows.append((d["kind"], nid, "world" if n is not None else "out", bool((d.get("looks") or [None] * 99)[i]),
                             bool(st["lk"][i]), bool(sm.get("hl")), ah.get("end_t") and round(ah["end_t"] - t0, 1)))
    for r in sorted(rows):
        print("%-7s %-6s %-5s looks=%-5s lk=%-5s hl=%-5s end_t-load=%s" % r)
    inw = [r for r in rows if r[2] == "world"]
    print("held in the world: %d, with a look on the tile: %d; out of the world: %d, with a look: %d"
          % (len(inw), sum(1 for r in inw if r[4]), len(rows) - len(inw), sum(1 for r in rows if r[2] == "out" and r[4])))
    from sentient.core import errors as ERR
    print('errors.counts():', ERR.counts())
    app.unload()
    shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    main()
