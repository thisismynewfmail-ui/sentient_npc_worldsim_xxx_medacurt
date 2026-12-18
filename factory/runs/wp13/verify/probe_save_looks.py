"""Probe on tests/data/save_v1 loaded with HEAD: after the load and 10 s of ticks (the player at the gate, the held women
live), do the held women's places carry looks (dev['looks'], state()['lk']), and is sm['hl'] cached?  Then: the player
walks away (they leave the world) - do the places still have no look?  Also: a save and reload mid-session keeps
looks/proc/p/locks/sab/g? and the end_t set at the first touch survives the reload."""
import json, os, shutil, sys, tempfile, time
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_saves as T
from sentient.app import App
from sentient.hollow import devices as D
data = tempfile.mkdtemp(prefix="v_save_looks_")
try:
    dst = os.path.join(data, "saves", T.WORLD)
    shutil.copytree(T.FIXTURE, dst)
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app.load_world(T.WORLD)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    s, conn, ws = T.join(app)
    H = s.hollow
    mgr = s.npcs
    for _ in range(200):
        s._tick(0.05)
    held = [(h, d) for h in H.hives.values() for d in h["devices"].values() if any(d.get("occ") or ())]
    nlook = sum(1 for h, d in held for l in (d.get("looks") or []) if l)
    nocc = sum(1 for h, d in held for o in d["occ"] if o)
    lk = [H.devices.state(h, d)["lk"] for h, d in held]
    hl = sum(1 for nid in mgr.index if (mgr.index[nid] or {}).get("hl"))
    live = sum(1 for n in mgr.active.values() if n.d.get("ahold"))
    print("after 10 s: %d occupied places (%d live held), %d looks written, lk non-null %d, sm['hl'] cached %d"
          % (nocc, live, nlook, sum(1 for x in lk for l in x if l), hl))
    ends = {n.id: n.d["ahold"].get("end_t") for n in mgr.active.values() if n.d.get("ahold")}
    # save and reload mid-session
    app.save_world() if hasattr(app, "save_world") else None
    try:
        app.unload()
    except Exception as e:
        print("unload raised", e)
    app2 = App(ROOT, data)
    app2.settings["llm"]["enabled"] = False
    app2.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app2.load_world(T.WORLD)
    while not (app2.job.get("done") or app2.job.get("error")):
        time.sleep(0.1)
    print("reload:", app2.job.get("error") or "done")
    s2, conn2, ws2 = T.join(app2)
    H2 = s2.hollow
    devs = [d for h in H2.hives.values() for d in h["devices"].values()]
    print("after reload: records with looks %d/%d, proc %d, g %d" % (sum(1 for d in devs if "looks" in d), len(devs),
          sum(1 for d in devs if "proc" in d), sum(1 for d in devs if "g" in d)))
    kept = []
    for nid, e in ends.items():
        r = s2.npcs.load_record(nid) or {}
        kept.append((nid, e, (r.get("ahold") or {}).get("end_t")))
    print("end_t before/after reload (first 6):", kept[:6])
    for _ in range(100):
        s2._tick(0.05)
    print("ticks after reload ok; held still:", sum(1 for n in s2.npcs.active.values() if n.d.get("ahold")))
    app2.unload()
finally:
    shutil.rmtree(data, ignore_errors=True)
