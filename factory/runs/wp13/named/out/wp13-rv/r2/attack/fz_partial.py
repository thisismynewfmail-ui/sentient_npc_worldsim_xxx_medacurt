"""PF (my own, focus 1): partial records - the real M0 hive's 50 device records (tests/data/save_v1) and v1 / v2 records made today, with a key
missing, a list cut short or grown, a list entry None - through index_hive, _heal, the tile and the whole state, a join, the seats of every slot, the
stores and the ways out; on two trees (cwd).  Prints what raises; with a JSON path writes every outcome (for fz_diff-like comparison)."""
import contextlib, copy, io, json, os, sys, traceback
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import hollowstand as HS
from sentient.world import blocks as B
from sentient.hollow import devices as D, stamp as ST, hive_gen as G1
from sentient.hollow.manager import HollowManager
from sentient.core import errors as ERR
FIX = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/rv-wp13/tests/data/save_v1/hollow.json"


class World:
    def __init__(self):
        self.b, self.t = {}, {}

    def get(self, x, y, z):
        return self.b.get((x, y, z), 0)

    def get_meta(self, *a):
        return 0

    def get_tile(self, *a):
        return None

    def update_tile(self, x, y, z, t, notify=False):
        self.t[(x, y, z)] = t
        return True


def where(e):
    fr = [f for f in traceback.extract_tb(e.__traceback__) if os.sep + "sentient" + os.sep in f.filename]
    f = fr[-1] if fr else traceback.extract_tb(e.__traceback__)[-1]
    return "%s in %s:%s" % (type(e).__name__, os.path.basename(f.filename), f.name)


def variants(rec):
    for k in rec:
        r = copy.deepcopy(rec); r.pop(k)
        yield "no " + k, r
        v = rec[k]
        if isinstance(v, list) and v:
            r = copy.deepcopy(rec); r[k] = r[k][:-1]
            yield "short " + k, r
            r = copy.deepcopy(rec); r[k] = []
            yield "empty " + k, r
            r = copy.deepcopy(rec); r[k] = r[k] + [copy.deepcopy(r[k][-1])]
            yield "long " + k, r
            r = copy.deepcopy(rec); r[k][0] = None
            yield "first None " + k, r
            if isinstance(v[0], list) and v[0]:
                r = copy.deepcopy(rec); r[k][0] = r[k][0][:-1]
                yield "first cut " + k, r
                r = copy.deepcopy(rec); r[k][0][0] = None
                yield "first[0] None " + k, r
        if isinstance(v, dict) and v:
            r = copy.deepcopy(rec); r[k] = {}
            yield "empty " + k, r


def run(hive0, dev0, gen, out, tag):
    for name, rec in variants(dev0):
        for op in ("index", "heal", "tile", "state", "join", "put_out", "free_out"):
            if op == "state" and not hasattr(D.Devices, "state"):
                continue
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
                H = HS.stand_h()
                H.s.world = World()
                a = dev0["a"]
                H.s.player.pos = [a[0] + 2.0, a[1] + 0.0, a[2] + 2.0]
                hive = copy.deepcopy(hive0)
                r = copy.deepcopy(rec)
                other = copy.deepcopy(dev0); other["id"] = "zz:other:1"; other["a"] = [a[0] + 4, a[1], a[2]]; other["occ"] = [None] * len(other.get("occ") or ())
                hive["devices"] = {dev0["id"]: r, other["id"]: other}
                H.hives[hive["id"]] = hive
                for d in (dev0, other):
                    H.s.world.b[tuple(d["a"])] = B.HOLLOW_DEVICE[d["kind"]]
                try:
                    if op != "index":
                        H.devices.index_hive(hive)
                except Exception:
                    out["%s|%s|%s" % (tag, name, op)] = "ok (index raises)"
                    continue
                try:
                    if op == "index":
                        H.devices.index_hive(hive); res = "ok"
                    elif op == "heal":
                        HollowManager._heal(H); res = "ok"
                    elif op == "tile":
                        t = H.devices.tile(hive, r); json.dumps(t); res = "ok"
                    elif op == "state":
                        t = H.devices.state(hive, r); json.dumps(t); res = "ok"
                    elif op == "join":
                        H.devices.send_states(None)
                        res = "ok sent %d" % sum(1 for _, m in H.s.sent if isinstance(m, dict) and m.get("t") == "hdev_state")
                    elif op == "put_out":
                        HS.woman(H, "pw", seed=3)
                        for s in range(max(1, int(dev0.get("slots", 1)))):
                            if (r.get("occ") or [1])[min(s, len(r.get("occ") or [1]) - 1)] is None:
                                H.devices.put_record("pw", dev0["id"], s, by="a1")
                        res = "ok"
                    else:
                        for s, nid in enumerate(list(dev0.get("occ") or ())):
                            if nid:
                                H.devices.release_record(nid, "admin")
                        res = "ok"
                except Exception as e:
                    res = "RAISE " + where(e)
            out["%s|%s|%s" % (tag, name, op)] = res


def main():
    out = {}
    hj = json.load(open(FIX, encoding="utf-8"))
    hives = hj.get("hives") or {}
    n = 0
    for hid, hv in hives.items():
        seen = {}
        for dev in hv["devices"].values():
            key = (dev["kind"], bool(any(dev.get("occ") or ())))
            if seen.get(key, 0) >= 1:
                continue
            seen[key] = seen.get(key, 0) + 1
            h0 = {k: v for k, v in hv.items() if k != "devices"}
            run(h0, dev, 1, out, "M0 %s %s" % (dev["kind"], "held" if key[1] else "free")); n += 1
    # records made today: v1 blueprints' (every holding kind)
    H = HS.stand_h()
    plan = G1.build_hive(4242, "labor", "medium")
    hive = HS._base_record("new", 7, "labor", "medium", (1000, 100, 1000))
    to_world, rot = ST.transform(hive, plan)
    seen = set()
    for spec in plan["devices"]:
        if spec["kind"] in seen or spec["kind"] not in D.KINDS:
            continue
        seen.add(spec["kind"])
        dev = H.devices.make(hive, spec, to_world, rot)
        dev["occ"] = ["n%d" % i for i in range(len(dev["occ"]))]
        run({k: v for k, v in hive.items() if k != "devices"}, dev, 1, out, "new %s" % spec["kind"]); n += 1
    print("records %d, cases %d, raising %d" % (n, len(out), sum(1 for v in out.values() if v.startswith("RAISE"))))
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"))


main()
