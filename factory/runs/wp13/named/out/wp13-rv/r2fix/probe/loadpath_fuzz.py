"""LF (the fixer's own): junk in the fields framework v2 reads, planted BEFORE index_hive as a save has it (the re-verifier's fz_records plants it
after), then what a load and the first seconds do: index_hive, _heal, every device's tile and state, a join, a push, a rescue.  Only the kinds and
shapes the upstream suite (tests/test_hollow_kept.py junk) does not try: a console's own entry, a machine with no places, one with several.
cwd = the tree under test."""
import contextlib, copy, io, json, math, os, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests")); sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.core import errors as ERR
from sentient.hollow import devices as D, stamp as ST, hive_gen as G1
from sentient.hollow.manager import HollowManager
from sentient.world import blocks as B
NAN, INF = float("nan"), float("inf")


class World:
    def __init__(self):
        self.b = {}

    def get(self, x, y, z):
        return self.b.get((x, y, z), 0)

    def get_meta(self, *a):
        return 0

    def get_tile(self, *a):
        return None

    def update_tile(self, *a, **k):
        return True


PLAN = G1.build_hive(4242, "labor", "medium")


def scene(kind):
    """Three machines of one hive, the middle one of the kind asked (a real v1 blueprint's), a woman held in each place it has."""
    H = HS.stand_h()
    H.s.world = World()
    hive = HS._base_record("lf", 7, "labor", "medium", (1000, 100, 1000))
    hive["devices"] = {}
    H.hives["lf"] = hive
    to_world, rot = ST.transform(hive, PLAN)
    specs = [next(s for s in PLAN["devices"] if s["kind"] == k) for k in ("cocoon", kind, "frame")]
    devs = [H.devices.make(hive, s, to_world, rot) for s in specs]
    for d in devs:
        hive["devices"][d["id"]] = d
        H.s.world.b[tuple(d["a"])] = B.HOLLOW_DEVICE[d["kind"]]
    H.devices.index_hive(hive)
    H.s.player.pos = [devs[1]["a"][0] + 0.5, devs[1]["a"][1] + 0.0, devs[1]["a"][2] + 0.5]
    wom = []
    for i in range(len(devs[1]["occ"])):
        n = HS.woman(H, "w%d" % i, seed=20 + i)
        HS.hold_in(H, hive, devs[1], n, i)
        n.d["taken"] = {"hive": "lf", "stage": "held", "dev": devs[1]["id"], "slot": i}
        H.s.npcs.index[n.id]["taken"] = dict(n.d["taken"])
        wom.append(n)
    return H, hive, devs, wom


def where(e):
    fr = [f for f in traceback.extract_tb(e.__traceback__) if os.sep + "sentient" + os.sep in f.filename]
    return "%s in %s" % (type(e).__name__, fr[-1].name if fr else "?")


def strict(m):
    try:
        json.dumps(m, allow_nan=False)
        return True
    except (TypeError, ValueError):
        return False


def run(kind, plant):
    H, hive, devs, wom = scene(kind)
    want = copy.deepcopy(H.devices.state(hive, devs[1])["g"])
    far = 1e9
    H.s.player.pos = [devs[1]["a"][0] + 0.5, devs[1]["a"][1] + 0.0, devs[1]["a"][2] + 0.5]
    plant(hive, devs[1])
    for d in devs:
        d.pop("g", None)                                      # (a v1 save's record has none)
    out = []
    e0 = dict(ERR.counts())
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        for name, fn in (("index_hive", lambda: H.devices.index_hive(hive)), ("_heal", lambda: HollowManager._heal(H)),
                         ("state", lambda: H.devices.state(hive, hive["devices"][devs[1]["id"]])),
                         ("push", lambda: H.devices.push(devs[1]["id"])), ("join", lambda: H.devices.send_states(None))):
            try:
                r = fn()
                if name == "state":
                    if not strict(r):
                        out.append("state: not JSON")
                    if r["g"] != want:
                        out.append("g %r, was %r" % (r["g"], want))
            except Exception as e:
                out.append("%s: %s" % (name, where(e)))
        for n in wom:
            try:
                H.devices.release(n, "freed", by="player")
                if n.d.get("ahold") or (n.d.get("taken") or {}).get("stage") != "loose":
                    out.append("%s not let go (%s)" % (n.id, (n.d.get("taken") or {}).get("stage")))
            except Exception as e:
                out.append("release: %s" % where(e))
    out += sorted("reported %s" % (k,) for k, v in ERR.counts().items() if e0.get(k) != v)
    return out


FRAMES = [("None", None), ("5", 5), ("[]", []), ("[1,2]", [1, 2]), ("['x',0,0,0]", ["x", 0, 0, 0]), ("[None,0,0,0]", [None, 0.0, 0.0, 0.0]),
          ("[nan,..]", [NAN, 0.0, 0.0, 0.0]), ("[inf,..]", [INF, 0.0, 0.0, 0.0]), ("[True,..]", [True, 0, 0, 0]), ("{}", {})]
CELLS = [("[inf,0,0]", [INF, 0, 0]), ("[-inf,0,0]", [-INF, 0, 0]), ("[nan,0,0]", [NAN, 0, 0]), ("'1e400,0,0'", "1e400,0,0"), ("[None]*3", [None] * 3),
         ("5", 5), ("['x',0,0]", ["x", 0, 0]), ("{}", {}), ("[[1],0,0]", [[1], 0, 0]), ("[1,2]", [1, 2])]
tot = bad = 0
print("tree", ROOT)


def case(what, kind, plant):
    global tot, bad
    tot += 1
    r = run(kind, plant)
    if r:
        bad += 1
        print("  BAD %-46s %s" % (what, "; ".join(r)[:260]))


for lab, c in CELLS:
    case("consoles [{cell: %s}]" % lab, "frame", lambda h, d, c=c: h.__setitem__("consoles", [{"cell": copy.deepcopy(c), "dev": d["id"]}]))
for kind in ("dynamo", "frame", "vine", "skinvat", "rest", "nexus", "maw"):
    H, hive, devs, wom = scene(kind)
    n = len(devs[1]["occ"])
    for lab, f in FRAMES:
        for i in range(max(1, n)):
            def plant(h, d, f=f, i=i, n=n):
                b = list(d.get("body") or [])
                if n:
                    b[i] = copy.deepcopy(f)
                else:
                    b = [copy.deepcopy(f)]
                d["body"] = b
            case("%s (%d places) body[%d] = %s" % (kind, n, i, lab), kind, plant)
    for lab, v in (("5", 5), ("True", True), ("'x'", "x"), ("{'a':1}", {"a": 1}), ("None", None)):
        case("%s body = %s" % (kind, lab), kind, lambda h, d, v=v: d.__setitem__("body", copy.deepcopy(v)))
print("cases %d, bad %d" % (tot, bad))
