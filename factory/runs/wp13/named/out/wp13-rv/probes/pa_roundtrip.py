"""PA (re-verify, focus 1): the M0 save (tests/data/save_v1) migrates whole and nothing is lost on a second and a third
save and load.  Session 1: load, join, 10 s; snapshot every held woman (place, look on the place, the tile's lk, the
index cache hl, end_t, med, crown, body vitals).  Save (App.unload).  Read the saved files from disk.  Session 2: load,
join - compare BEFORE any tick, then 10 s more.  Save, session 3: load, join, compare again.  Prints DIFF lines and a
summary; exits 0.  Run from a worktree root."""
import functools, json, os, shutil, sys, time, tempfile
print = functools.partial(print, flush=True)
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_saves as T
from sentient.app import App
from sentient.hollow import devices as D
from sentient.core import errors as ERR

BODY_KEYS = ("blood", "hr", "sys_bp", "spo2", "temp", "consciousness", "pain", "sedation", "hunger", "thirst", "energy",
             "stamina", "bone", "alive")


def load(data):
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app.load_world(T.WORLD)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    if app.job.get("error"):
        print("LOAD ERROR", app.job.get("error"))
    return app


def snap(s, held0):
    H, mgr = s.hollow, s.npcs
    out = {}
    for nid in held0:
        n = mgr.active.get(nid)
        rec = n.d if n is not None else (mgr.load_record(nid) or {})
        ah = rec.get("ahold") or {}
        hv, dv = H.devices.get(ah.get("dev"))
        slot = ah.get("slot")
        row = {"world": n is not None, "dev": ah.get("dev"), "slot": slot, "end_t": ah.get("end_t"),
               "occ_ok": bool(dv is not None and isinstance(slot, int) and dv["occ"][slot] == nid)}
        if dv is not None and isinstance(slot, int):
            lk = dv.get("looks") if isinstance(dv.get("looks"), list) else []
            row["look"] = lk[slot] if slot < len(lk) else None
            row["lk"] = H.devices.state(hv, dv)["lk"][slot]
        row["hl"] = (mgr.index.get(nid) or {}).get("hl")
        row["med"] = json.dumps(rec.get("med") or {}, sort_keys=True)
        row["crown"] = bool(rec.get("crown"))
        if n is not None:
            b = n.body.to_json()
        else:
            b = rec.get("body") or {}
        row["body"] = {k: (round(b.get(k), 1) if isinstance(b.get(k), float) else b.get(k)) for k in BODY_KEYS}
        if n is not None:
            row["live_look"] = D.look_of(n)
        out[nid] = row
    return out


def ghosts(s):
    H = s.hollow
    bad = []
    for h in H.hives.values():
        for d in h["devices"].values():
            st = H.devices.state(h, d)
            for i, x in enumerate(st["lk"]):
                if x and not d["occ"][i]:
                    bad.append((d["id"], i, "free place shows a look"))
                if x and d["occ"][i]:
                    sm = s.npcs.index.get(d["occ"][i]) or {}
                    n = s.npcs.active.get(d["occ"][i])
                    if n is not None and x != D.look_of(n):
                        bad.append((d["id"], i, "occupied place shows a look not hers"))
            lk = d.get("looks")
            if isinstance(lk, list) and len(lk) != len(d["occ"]):
                bad.append((d["id"], "looks len %d occ %d" % (len(lk), len(d["occ"]))))
    return bad


def compare(tag, a, b, tol_body=None):
    diffs = []
    for nid in a:
        ra, rb = a[nid], b.get(nid) or {}
        for k in ("dev", "slot", "occ_ok", "look", "lk", "hl", "end_t", "crown", "med"):
            if ra.get(k) != rb.get(k):
                diffs.append((nid, k, ra.get(k), rb.get(k)))
        for k, v in ra["body"].items():
            w = rb.get("body", {}).get(k)
            if isinstance(v, (int, float)) and isinstance(w, (int, float)) and not isinstance(v, bool):
                if tol_body is not None and abs(v - w) > tol_body.get(k, 1.0):
                    diffs.append((nid, "body." + k, v, w))
            elif v != w:
                diffs.append((nid, "body." + k, v, w))
    for d in diffs:
        print("DIFF %s %s" % (tag, d))
    print("%s: %d differences over %d held women" % (tag, len(diffs), len(a)))
    return diffs


def main():
    hives0, held0, scar0, recs0 = T.saved()
    data = tempfile.mkdtemp(prefix="pa_")
    shutil.copytree(T.FIXTURE, os.path.join(data, "saves", T.WORLD))
    ERR_START = dict(ERR.counts())
    # -- session 1
    app = load(data)
    s, conn, ws = T.join(app)
    for _ in range(200):
        s._tick(0.05)
    S1 = snap(s, held0)
    g1 = ghosts(s)
    print("session 1: held in the world %d; with a look %d; ghosts %s" % (sum(1 for r in S1.values() if r["world"]),
                                                                       sum(1 for r in S1.values() if r.get("look")), g1))
    for nid, r in sorted(S1.items()):
        print("  S1", nid, r["dev"], r["slot"], "look" if r.get("look") else "NO LOOK", "end_t", r["end_t"],
              "live==look" if r.get("live_look") == r.get("look") else "live!=look")
    app.unload()
    # -- what is on disk now
    wdir = os.path.join(data, "saves", T.WORLD)
    hj = json.load(open(os.path.join(wdir, "hollow.json"), encoding="utf-8"))
    idx = json.load(open(os.path.join(wdir, "npcs", "_index.json"), encoding="utf-8"))
    idx_items = idx.get("index", idx) if isinstance(idx, dict) else {}
    disk_bad = []
    for nid, r in S1.items():
        dv = None
        for hv in (hj.get("hives") or {}).values():
            dv = (hv.get("devices") or {}).get(r["dev"]) or dv
        if dv is None:
            disk_bad.append((nid, "device gone from hollow.json"))
            continue
        if dv["occ"][r["slot"]] != nid:
            disk_bad.append((nid, "occ on disk", dv["occ"][r["slot"]]))
        lk = dv.get("looks") if isinstance(dv.get("looks"), list) else []
        if (lk[r["slot"]] if r["slot"] < len(lk) else None) != r.get("look"):
            disk_bad.append((nid, "look on disk", lk[r["slot"]] if r["slot"] < len(lk) else None, r.get("look")))
        for kk in ("proc", "p", "locks", "sab", "looks", "g"):
            pass
        rec = json.load(open(os.path.join(wdir, "npcs", nid + ".json"), encoding="utf-8"))
        if (rec.get("ahold") or {}).get("end_t") != r["end_t"]:
            disk_bad.append((nid, "end_t on disk", (rec.get("ahold") or {}).get("end_t"), r["end_t"]))
    runtime_keys = [k for hv in (hj.get("hives") or {}).values() for dv in (hv.get("devices") or {}).values()
                    for k in ("sent", "holding", "traces", "logs", "lockrt", "say", "by_console") if k in dv]
    saved_v2 = sorted({k for hv in (hj.get("hives") or {}).values() for dv in (hv.get("devices") or {}).values()
                       for k in ("looks", "proc", "p", "locks", "sab", "g") if k in dv})
    print("on disk after save 1: problems %s; runtime keys in hollow.json %s; v2 keys saved %s" % (disk_bad, runtime_keys,
                                                                                                   saved_v2))
    # index cache on disk
    hl_disk = {}
    try:
        for nid in held0:
            e = None
            if isinstance(idx_items, dict):
                e = idx_items.get(nid)
            elif isinstance(idx_items, list):
                e = next((x for x in idx_items if isinstance(x, dict) and x.get("id") == nid), None)
            hl_disk[nid] = (e or {}).get("hl")
    except Exception as ex:
        print("index read", repr(ex))
    print("hl on disk == S1 hl: %d of %d" % (sum(1 for nid in held0 if hl_disk.get(nid) == S1[nid]["hl"]), len(held0)))
    # -- session 2: compare before any tick
    app = load(data)
    s, conn, ws = T.join(app)
    S2a = snap(s, held0)
    tol = {"blood": 60.0, "hr": 40.0, "sys_bp": 30.0, "spo2": 4.0, "temp": 0.6, "consciousness": 0.3, "pain": 0.3,
           "sedation": 0.3, "hunger": 0.1, "thirst": 0.1, "energy": 0.1, "stamina": 0.3, "bone": 0.01}
    compare("load2-before-tick", S1, S2a, tol)
    for _ in range(200):
        s._tick(0.05)
    S2 = snap(s, held0)
    compare("load2-after-10s", S1, S2, tol)
    print("session 2 ghosts:", ghosts(s))
    let_go = [nid for nid in held0 if not S2[nid]["dev"]]
    print("session 2 let go:", let_go)
    app.unload()
    # -- session 3
    app = load(data)
    s, conn, ws = T.join(app)
    S3 = snap(s, held0)
    compare("load3-before-tick", S2, S3, tol)
    print("session 3 ghosts:", ghosts(s))
    errs = {k: v for k, v in ERR.counts().items() if ERR_START.get(k) != v}
    print("errors.counts() new:", errs)
    app.unload()
    shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    main()
