"""LJ (the fixer's own; the re-verifier's pb_junk_load.py with my variants): the real M0 save (tests/data/save_v1) with junk planted in hollow.json,
loaded whole by the App, joined, run 5 s, one held woman of the junk device freed by the player.  cwd = the tree under test."""
import functools, json, os, shutil, sys, time, tempfile
print = functools.partial(print, flush=True)
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_saves as T
from sentient.app import App
from sentient.core import errors as ERR
INF = float("inf")
FIXED = ("vine", "skinvat", "rest", "nexus")


def mutate(wdir, variant):
    hp = os.path.join(wdir, "hollow.json")
    hj = json.load(open(hp, encoding="utf-8"))
    hv = hj["hives"]["h1"]
    devs = hv["devices"]
    held = [d for d in devs.values() if any(d.get("occ") or ())]
    fixed = [d for d in devs.values() if d["kind"] in FIXED]
    d = None
    if variant == "consoles=5":
        hv["consoles"] = 5
    elif variant == "consoles cell inf":
        hv["consoles"] = [{"cell": [INF, 0, 0], "dev": held[0]["id"]}]
    elif variant == "body frame word":
        d = held[0]; d["body"][0] = ["x", 0, 0, 0]
    elif variant == "body a number":
        d = held[0]; d["body"] = 5
    elif variant == "fixture body word":
        d = fixed[0]; d["body"] = [["x", 0, 0, 0]]
    elif variant == "fixture body None":
        d = fixed[0]; d["body"] = [None]
    json.dump(hj, open(hp, "w", encoding="utf-8"))
    return d["id"] if d else None


def one(variant):
    data = tempfile.mkdtemp(prefix="lj_")
    wdir = os.path.join(data, "saves", T.WORLD)
    shutil.copytree(T.FIXTURE, wdir)
    did = mutate(wdir, variant)
    e0 = dict(ERR.counts())
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app.load_world(T.WORLD)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    if app.job.get("error"):
        print("%-20s LOAD FAILED: %s" % (variant, str(app.job.get("error"))[:300].replace("\n", " | ")))
        try:
            app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
        return
    s, conn, ws = T.join(app)
    H = s.hollow
    n_dev = sum(len(h["devices"]) for h in H.hives.values())
    n0 = len([m for m in ws.sent if isinstance(m, dict) and m.get("t") == "hdev_state"])
    for _ in range(100):
        s._tick(0.05)
    try:                                              # (a second join, the chunks all in by now)
        sent = H.devices.send_states(conn)
    except Exception as e:
        sent = "RAISES %s" % e
    raised = []
    for h in H.hives.values():
        for dv in h["devices"].values():
            try:
                H.devices.state(h, dv)
            except Exception as e:
                raised.append((dv["kind"], type(e).__name__))
    held_ok = sum(1 for h in H.hives.values() for d in h["devices"].values() for o in d["occ"] if o)
    freed = ""
    if did:
        h, dv = H.devices.get(did)
        nid = next((o for o in dv["occ"] if o), None)
        n = s.npcs.active.get(nid) if nid else None
        if n is not None:
            H.devices.release(n, "freed", by="player")
            freed = "; she is freed: stage %s, place %s" % ((n.d.get("taken") or {}).get("stage"), dv["occ"])
    new = {str(k): v for k, v in ERR.counts().items() if e0.get(k) != v}
    print("%-20s load ok; join sent %d, a second join %s of %d devices; held after 5 s %d; tiles that raise %s%s; reported %s"
          % (variant, n0, sent, n_dev, held_ok, raised[:3], freed, new))
    app.unload()
    shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    for v in (sys.argv[1:] or ["control", "consoles=5", "consoles cell inf", "body frame word", "body a number", "fixture body word", "fixture body None"]):
        one(v)
