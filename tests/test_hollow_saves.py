"""Old saves keep working (plan.md WP-20; audit 3.2; integration F-1, F-13, F-14): tests/data/save_v1/ is a small world
saved by mainline at M0 (2ace123, before the factory's framework and before WP-08) - one v1 hive, prefilled, with women
held in its devices (some in the world when it was saved) and one woman marked with the old Maw's "scar" - made by a
scratch script and copied in (never written by a tool into the repository).  Loaded with today's code:

  * the v1 hive restores as v1 (no "gen": generator 1's plan and stamp), every device record back;
  * held women keep their places: every device's occupants and every held record's device and slot as saved;
  * nobody is rotated by the load: a held woman's record has no session end in an old save - it is set on her first
    touch to now plus what is left of her session, never 0 and never in the past; in the first seconds nobody is let go;
  * the scar reads faded: no glow, no snapshot mark, the record's old word left as it was;
  * records migrate on their first write: an old device record has no looks, proc, p, locks, sab or g until written;
    the tile reads it as it is (no private key shown), state() makes its geometry; a put writes its looks.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_saves.py
"""
import json
import math
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

FIXTURE = os.path.join(ROOT, "tests", "data", "save_v1")
WORLD = "SaveV1"
FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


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


def join(app, around=3):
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


def saved():
    """What the fixture holds, read from its own files: the hives, who was held where, the scarred woman."""
    hj = json.load(open(os.path.join(FIXTURE, "hollow.json"), encoding="utf-8"))
    hives = hj.get("hives") or {}
    held = {}
    for hid, hv in hives.items():
        for dev in (hv.get("devices") or {}).values():
            for slot, nid in enumerate(dev.get("occ") or ()):
                if nid:
                    held[nid] = (dev["id"], slot)
    scar = []
    recs = {}
    for root, dirs, files in os.walk(FIXTURE):
        for f in files:
            if f.endswith(".json") and f[:-5] in held or f.endswith(".json") and root.endswith("npcs"):
                try:
                    r = json.load(open(os.path.join(root, f), encoding="utf-8"))
                except ValueError:
                    continue
                if isinstance(r, dict) and r.get("id"):
                    recs[r["id"]] = r
                    if (r.get("med") or {}).get("mark") == "scar":
                        scar.append(r["id"])
    return hives, held, scar, recs


def main():
    from sentient.app import App
    from sentient.hollow import devices as D
    from sentient.hollow import dev_cradle as DC
    from sentient.hollow import hooks as HK
    from sentient.world import blocks as B
    t0 = time.time()
    hives0, held0, scar0, recs0 = saved()
    check(len(hives0) >= 1 and all(not hv.get("gen") or int(hv.get("gen")) == 1 for hv in hives0.values()),
          "the fixture holds v1 hives only (%d; no gen)" % len(hives0))
    check(len(held0) >= 6, "the fixture holds women in devices (%d)" % len(held0))
    check(len(scar0) == 1, "the fixture holds one woman with the old Maw's scar (%s)" % scar0)
    data = tempfile.mkdtemp(prefix="hollow_saves_")
    try:
        dst = os.path.join(data, "saves", WORLD)
        shutil.copytree(FIXTURE, dst)
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
        app.load_world(WORLD)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.1)
        check(not app.job.get("error"), "the old save loads (%s)" % (app.job.get("error") or "done"))
        s, conn, ws = join(app)
        H = s.hollow
        mgr = s.npcs
        load_t = s.clock.t
        # -- the v1 hive restores as v1 ------------------------------------------------------------------------------
        check(set(H.hives) == set(hives0) and all(int(h.get("gen", 1) or 1) == 1 for h in H.hives.values()),
              "every hive is back, still v1 (no gen): %s" % sorted(H.hives))
        same_devs = all(set(H.hives[h]["devices"]) == set(hives0[h]["devices"]) for h in hives0 if h in H.hives)
        check(same_devs, "every device record is back")
        # -- held women keep their places (before the first tick) --------------------------------------------------
        moved = []
        for nid, (did, slot) in held0.items():
            hv, dev = H.devices.get(did)
            rec = mgr.load_record(nid) or {}
            ah = rec.get("ahold") or {}
            if dev is None or dev["occ"][slot] != nid or ah.get("dev") != did or ah.get("slot") != slot:
                moved.append(nid)
        check(not moved, "every held woman is in her place after the load (%d of %d)" % (len(held0) - len(moved), len(held0)))
        # -- records migrate on their first write -----------------------------------------------------------------
        devs = [d for h in H.hives.values() for d in h["devices"].values()]
        raw = [d for h in hives0.values() for d in h["devices"].values()]
        fresh = [k for k in ("looks", "proc", "p", "locks", "sab", "g") if any(k in d for d in raw)]
        check(not fresh or fresh == ["proc"], "the old records carry none of the framework v2 records (%s)" % (fresh or "none"))
        # every key an old record keeps in st is one its row publishes (the M0 save keeps no private st key): its tile
        # shows the record's st whole, key for key, with fault/broken from the record - nothing the v1 browser read lost
        st_bad = []
        for d in devs:
            keys = D.shown_keys(d["kind"])
            want = dict(d.get("st") or {})
            want.update({k: 1 for k in ("fault", "broken") if d.get(k)})
            t = H.devices.tile(H.hives[H.devices.where[d["id"]]], d)
            if keys is None or not set(d.get("st") or {}) <= keys or t["st"] != want:
                st_bad.append(d["id"])
        tiles_ok = all(set(H.devices.tile(H.hives[H.devices.where[d["id"]]], d)) ==
                       {"type", "kind", "dev", "v", "f", "occ", "pw", "st", "cfg"} for d in devs)
        geo = [H.devices.state(H.hives[H.devices.where[d["id"]]], d)["g"] for d in devs]
        check(not st_bad and tiles_ok and all(isinstance(g.get("sc"), list) and len(g["sc"]) == len(d.get("body") or ())
                                              for g, d in zip(geo, devs)),
              "an old record's tile is read as it is - its st whole (every key it keeps is published: %d records), the "
              "tile's fields - and its geometry made from its bodies (%s)" % (len(devs), st_bad[:3] or "all"))
        # ... and a private key an older record kept in st (planted on a real old record): never shown, read in both
        # places, moved to proc on the first write - the record's published keys untouched
        fr0 = next(d for d in devs if d["kind"] == "frame")
        st0 = dict(fr0["st"])
        fr0["st"]["old_pend"] = 0.7
        hv0 = H.hives[H.devices.where[fr0["id"]]]
        hidden = "old_pend" not in H.devices.tile(hv0, fr0)["st"] and D.private(fr0, "old_pend") == 0.7
        D.set_private(fr0, "old_pend", 0.9)
        check(hidden and fr0["st"] == st0 and fr0["proc"].get("old_pend") == 0.9 and H.devices.tile(hv0, fr0)["st"] ==
              dict(st0, **{k: 1 for k in ("fault", "broken") if fr0.get(k)}),
              "an older record's private st key: hidden from the tile, read in both places, moved to proc on the first "
              "write (the frame's own proc kept: %s)" % sorted(fr0["proc"]))
        fr0["proc"].pop("old_pend", None)
        # -- nobody is rotated by the load; the session end set on the first touch, never 0 ---------------------------
        for _ in range(200):
            s._tick(0.05)
        live = [n for n in mgr.active.values() if n.d.get("ahold") and n.id in held0]
        capped = []
        for n in live:
            ah = n.d["ahold"]
            hv, dv = H.devices.get(ah.get("dev"))
            if dv is not None and D.session_s(H, hv, dv, ah.get("slot", 0)) is not None:
                capped.append((n.id, ah.get("end_t")))
        check(live and all(e is not None and e > load_t for _, e in capped),
              "the held women in the world: a session end on their first touch, ahead of the load - never 0 (%d live, %d "
              "with a time cap: %s)" % (len(live), len(capped), [round(e - load_t, 1) for _, e in capped][:6]))
        # -- the looks (G-1): her first touch in the world writes her live look on her place, cached (sm["hl"]) -------
        nolook = []
        for n in live:
            ah = n.d["ahold"]
            hv, dv = H.devices.get(ah.get("dev"))
            want, slot = D.look_of(n), ah.get("slot", 0)
            lk = dv.get("looks") if isinstance(dv.get("looks"), list) else []
            if not (want and slot < len(lk) and lk[slot] == want and H.devices.state(hv, dv)["lk"][slot] == want and
                    (mgr.index.get(n.id) or {}).get("hl") == want and len(lk) == len(dv["occ"])):
                nolook.append(n.id)
        check(live and not nolook,
              "every held woman of the old save in the world: her look on her place after her first touch - the record "
              "migrated (looks a slot), the tile's lk, the cache sm['hl'] (%d of %d; %s)"
              % (len(live) - len(nolook), len(live), nolook[:4] or "all"))
        ghost = [(d["id"], i) for d in devs for i, x in enumerate(H.devices.state(H.hives[H.devices.where[d["id"]]], d)["lk"])
                 if x and not d["occ"][i]]
        check(not ghost, "no free place shows a look (%s)" % (ghost[:3] or "none"))
        let_go = [nid for nid in held0 if not (mgr.load_record(nid) or {}).get("ahold")]
        check(len(let_go) <= max(1, len(held0) // 10),
              "nobody is rotated by the load: after 10 s %d of %d held women let go (only the Cantor's own decisions may "
              "move one: %s)" % (len(let_go), len(held0), let_go[:4]))
        # -- the scar reads faded ------------------------------------------------------------------------------------
        nid = scar0[0] if scar0 else None
        rec = mgr.load_record(nid) if nid else None
        n = mgr.active.get(nid) if nid else None
        d = n.d if n is not None else (rec or {})
        glows = DC.mark_glows(d, s.clock.t)
        e = {}
        if n is not None:
            HK.snapshot(mgr, n, e)
        check(rec is not None and not glows and "mark" not in e and ((d.get("med") or {}).get("mark") in ("scar", None)),
              "the old scar reads faded: no glow, no snapshot mark (%s, %s)" % ("in the world" if n else "out of it",
                                                                                (d.get("med") or {}).get("mark")))
        # -- a transfer into an old record never written (no looks yet): its looks made a slot, hers written, her old
        #    place's cleared ------------------------------------------------------------------------------------------
        cands = []
        for h in H.hives.values():
            for dv in h["devices"].values():
                k = D.KINDS.get(dv["kind"])
                if k is not None and k.holds and not k.stasis and dv.get("on", True) and not dv.get("broken") and \
                        H.devices.free_slot(dv) is not None and dv["kind"] in ("cradle", "berth", "memory", "frame"):
                    cands.append((("looks" in dv), dv["id"], h, dv))
        cands.sort(key=lambda c: (c[0], c[1]))
        fr = cands[0][2:] if cands else None
        who = next((n for n in mgr.active.values() if n.d.get("ahold") and n.id in held0 and
                    (not fr or n.d["ahold"].get("dev") != fr[1]["id"])), None)
        if fr and who is not None:
            h, dv = fr
            had = "looks" in dv
            ah0 = dict(who.d["ahold"])
            hv_old, d_old = H.devices.get(ah0.get("dev"))
            why = H.devices.transfer(who, dv["id"], None, by=h.get("cantor"))
            look = (dv.get("looks") or [None] * 9)[dv["occ"].index(who.id)] if who.id in dv["occ"] else None
            old_lk = (d_old.get("looks") or [None] * 9)[ah0.get("slot", 0)]
            check(why is None and not had and isinstance(dv.get("looks"), list) and len(dv["looks"]) == len(dv["occ"]) and
                  look == D.look_of(who) and bool(look) and D.LOOK_RE.match(look) and d_old["occ"][ah0["slot"]] is None
                  and old_lk is None and H.devices.state(hv_old, d_old)["lk"][ah0["slot"]] is None,
                  "a transfer into an old record never written: its looks made a slot and hers written (%s); her old "
                  "place's cleared" % look)
        else:
            check(False, "a free old device and a live held woman to move (%s, %s)" % (bool(fr), who is not None))
        moved_back = [nid for nid in held0 if (mgr.load_record(nid) or {}).get("ahold", {}).get("hive") not in H.hives
                      and (mgr.load_record(nid) or {}).get("ahold")]
        check(not moved_back, "every hold names a hive that exists")
        app.unload()
    finally:
        shutil.rmtree(data, ignore_errors=True)
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
