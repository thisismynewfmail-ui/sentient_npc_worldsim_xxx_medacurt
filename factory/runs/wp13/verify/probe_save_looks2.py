"""Probe on tests/data/save_v1 with HEAD, in two processes (argv[1] = a|b, argv[2] = a scratch data dir):
 a: copy the fixture, load, 10 s of ticks with the player at the gate (held women live): do their places carry looks
    (dev['looks'], state()['lk']), is sm['hl'] cached?  The end_t set at the first touch.  Unload (it saves).
 b: load the saved world again: the records' framework v2 keys, the end_t kept, 5 s of ticks."""
import functools, json, os, shutil, sys, time
print = functools.partial(print, flush=True)
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_saves as T
from sentient.app import App
from sentient.hollow import devices as D
mode, data = sys.argv[1], sys.argv[2]
state_f = os.path.join(data, "_probe_state.json")
if mode == "a":
    shutil.rmtree(data, ignore_errors=True)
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
for _ in range(200 if mode == "a" else 100):
    s._tick(0.05)
held = [(h, d) for h in H.hives.values() for d in h["devices"].values() if any(d.get("occ") or ())]
nocc = sum(1 for h, d in held for o in d["occ"] if o)
nlook = sum(1 for h, d in held for l in (d.get("looks") or []) if l)
lk = [l for h, d in held for l in H.devices.state(h, d)["lk"] if l]
hl = sum(1 for nid in mgr.index if isinstance(mgr.index[nid], dict) and mgr.index[nid].get("hl"))
live = [n for n in mgr.active.values() if n.d.get("ahold")]
print("%s: %d occupied places (%d held women live), looks written %d, state() lk non-null %d, sm['hl'] cached %d"
      % (mode, nocc, len(live), nlook, len(lk), hl))
devs = [d for h in H.hives.values() for d in h["devices"].values()]
print("%s: records with looks %d/%d, proc %d, p %d, g %d" % (mode, sum(1 for d in devs if "looks" in d), len(devs),
      sum(1 for d in devs if "proc" in d), sum(1 for d in devs if "p" in d), sum(1 for d in devs if "g" in d)))
ends = {n.id: n.d["ahold"].get("end_t") for n in live}
if mode == "a":
    json.dump({"ends": ends, "t": s.clock.t}, open(state_f, "w"))
    print("a: end_t set (live, non-None):", sum(1 for v in ends.values() if v is not None), "clock", round(s.clock.t, 1))
else:
    was = json.load(open(state_f))
    kept = [(nid, e, (mgr.load_record(nid) or {}).get("ahold", {}).get("end_t")) for nid, e in was["ends"].items() if e is not None]
    print("b: end_t kept across the reload:", sum(1 for _, x, y in kept if x == y), "of", len(kept), kept[:3])
    print("b: held women still held:", sum(1 for nid in was["ends"] if (mgr.load_record(nid) or {}).get("ahold")), "of", len(was["ends"]))
app.unload()
print(mode, "unloaded")
os._exit(0)
