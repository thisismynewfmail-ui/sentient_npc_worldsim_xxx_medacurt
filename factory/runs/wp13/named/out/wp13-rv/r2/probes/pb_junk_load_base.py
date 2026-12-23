"""PB2-base (the same, runnable at the base 76526d4 which has no test_hollow_saves: the trunk's fixture) (re-verify, focus 1): the M0 save with junk in its records, loaded whole: does the load finish, does the join get
every device's state, do 5 s run, what is reported?  Variants:
  control  - the save as it is
  v2junk   - the framework v2 fields junk on several records: looks a string / a dict / ints / malformed, g a string,
             proc a list, p a string, locks an int, sab None; an index cache hl junk
  body     - one held device's saved body frame junk (["x", 0, 0, 0]) - a field framework v2's geometry() now reads
  consoles - the hive's consoles an int (a field framework v2's index_hive now reads)
Run from a worktree root (any tree)."""
import functools, json, os, shutil, sys, time, tempfile
print = functools.partial(print, flush=True)
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import types
TRUNK = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13"
T = types.SimpleNamespace(FIXTURE=os.path.join(TRUNK, "tests", "data", "save_v1"), WORLD="SaveV1")


class FakeWS:
    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)
        del self.sent[:-500]

    def send_text(self, t):
        try:
            self.sent.append(json.loads(t))
        except ValueError:
            pass
        del self.sent[:-500]


def _join(app, around=3):
    s = app.session
    s.stop()
    ws = FakeWS()
    conn = app.connect(ws)
    s._handle(conn, {"t": "join", "mature": True})
    w = s.world
    p = s.player
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-around, around + 1):
        for dz in range(-around, around + 1):
            w.wait_chunk(cx + dx, cz + dz, 60)
    return s, conn, ws


T.join = _join
from sentient.app import App
from sentient.core import errors as ERR


def mutate(wdir, variant):
    hp = os.path.join(wdir, "hollow.json")
    hj = json.load(open(hp, encoding="utf-8"))
    hv = hj["hives"]["h1"]
    devs = hv["devices"]
    held = [d for d in devs.values() if any(d.get("occ") or ())]
    if variant == "v2junk":
        junk = ["junk", {"a": 1}, [1, 2, 3, 4, 5], ["a:zz"]]
        for i, d in enumerate(held[:4]):
            d["looks"] = junk[i]
        for d, (k, v) in zip(list(devs.values())[10:15], (("g", "junk"), ("proc", [1, 2]), ("p", "x"), ("locks", 5),
                                                           ("sab", None))):
            d[k] = v
        ip = os.path.join(wdir, "npcs", "_index.json")
        idx = json.load(open(ip, encoding="utf-8"))
        items = idx.get("index", idx)
        some = [nid for d in held[:3] for nid in d["occ"] if nid]
        for j, nid in enumerate(some):
            e = items.get(nid) if isinstance(items, dict) else None
            if isinstance(e, dict):
                e["hl"] = [123, "a:zz", {"x": 1}][j % 3]
        json.dump(idx, open(ip, "w", encoding="utf-8"))
    elif variant == "body":
        d = held[0]
        d["body"][0] = ["x", 0, 0, 0]
        print("junk body on", d["id"])
    elif variant == "consoles":
        hv["consoles"] = 5
    json.dump(hj, open(hp, "w", encoding="utf-8"))


def one(variant):
    data = tempfile.mkdtemp(prefix="pb2_")
    wdir = os.path.join(data, "saves", T.WORLD)
    shutil.copytree(T.FIXTURE, wdir)
    if variant != "control":
        mutate(wdir, variant)
    e0 = dict(ERR.counts())
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app.load_world(T.WORLD)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    if app.job.get("error"):
        print("%-9s LOAD FAILED: %s" % (variant, str(app.job.get("error"))[:300]))
        try:
            app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
        return
    s, conn, ws = T.join(app)
    H = s.hollow
    states = [m for m in ws.sent if isinstance(m, dict) and m.get("t") == "hdev_state"]
    n_dev = sum(len(h["devices"]) for h in H.hives.values())
    for _ in range(100):
        s._tick(0.05)
    held_ok = sum(1 for h in H.hives.values() for d in h["devices"].values() for o in d["occ"] if o)
    new = {k: v for k, v in ERR.counts().items() if e0.get(k) != v}
    print("%-9s load ok; join sent %d hdev_state of %d devices; held after 5 s %d; reported %s"
          % (variant, len(states), n_dev, held_ok, new))
    app.unload()
    shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    for v in (sys.argv[1:] or ["control", "v2junk", "body", "consoles"]):
        one(v)
