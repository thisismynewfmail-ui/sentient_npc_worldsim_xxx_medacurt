"""Old saves keep working (plan.md WP-20; audit 3.2; integration F-1, F-13, F-14): tests/data/save_v1/ is a small world
saved by mainline at M0 (2ace123, before the factory's framework and before WP-08) - one v1 hive, prefilled, with women
held in its devices (some in the world when it was saved) and one woman marked with the old Maw's "scar" - made by a
scratch script and copied in (never written by a tool into the repository), its blocks since renumbered to today's ids
(world/blocks.py).  Loaded with today's code:

  * the v1 hive restores as v1 (no "gen": generator 1's plan and stamp), every device record back;
  * held women keep their places: every device's occupants and every held record's device and slot as saved;
  * nobody is rotated by the load: a held woman's record has no session end in an old save - it is set on her first
    touch to now plus what is left of her session, never 0 and never in the past; in the first seconds nobody is let go;
  * the scar reads faded: no glow, no snapshot mark, the record's old word left as it was;
  * records migrate on their first write: an old device record has no looks, proc, p, locks, sab or g until written;
    the tile reads it as it is (no private key shown), with the geometry made from its bodies; a put writes its looks;
  * a pregnant captive of an older save is let go by the load (decisions.md: the Hollow never holds one): saved in every
    way the hive holds someone - a loom and its crown, a berth, a frame, a pen, a cord, a stand, a ship's rack, loose,
    out of the world - and loaded again, each is free before the hive's gate, on the ground, her pregnancy put forward by
    the time she was held and no birth come of it; the alarm, and every other captive's place, as saved.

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


# ====================================================================== an older save's pregnant captives
# how she is held in the save, and whom of the fixture's captives it is done with (else one of the sort it has most of)
WAYS = (("a loom and its crown", "loom"), ("a berth", "berth"), ("a frame", "frame"), ("a dynamo", "dynamo"), ("a pen", "pen"),
        ("a cord", "pen"), ("a stand", "frame"), ("a ship's rack", "cocoon"), ("loose", "cocoon"), ("out of the world", "cradle"),
        ("out of the world, by the index alone", "echo"))


def plant(s):
    """The first load's world brought to what an older game could save, by the game's own hands: women the hive holds, each
    in another way, pregnant (that game never asked).  Returns {nid: (how, her pregnancy, since when she is held so)}."""
    from sentient.hollow import gallery as GAL
    from sentient.hollow import holds as HOLDS
    H, mgr, now = s.hollow, s.npcs, s.clock.t
    hive = next(iter(H.hives.values()))
    live = lambda nid: mgr.active.get(nid)                      # noqa: E731
    held = {}
    for nid in hive["captives"]:
        n = live(nid)
        if n is not None and not n.d.get("tether"):
            held.setdefault((n.d.get("ahold") or {}).get("kind") or (n.d.get("taken") or {}).get("stage"), []).append(n)
    unit = next((live(u) for u in hive["units"] if live(u) is not None and live(u).d["hollow"].get("caste") in
                 ("keeper", "reaper", "sentinel", "drone", "wright")), None)
    who, short = {}, []
    for how, kind in WAYS:
        if held.get(kind):
            who[how] = held[kind].pop(0)
        else:
            short.append(how)
    for how in short:
        most = max(held, key=lambda k: len(held[k]))
        if held[most]:
            who[how] = held[most].pop()
    for how in ("a cord", "a ship's rack", "loose"):            # (out of whatever device has her)
        if how in who and who[how].d.get("ahold"):
            H.devices.release(who[how], "transfer", unit.id if unit is not None else None)
    if "a cord" in who and unit is not None:
        HOLDS.tether_on(H, who["a cord"], unit.id, True)
    if "a ship's rack" in who:
        n, u = who["a ship's rack"], H.ships._of(hive)[0]
        u.update({"state": "cruise", "mission": {"kind": "abduct", "target": n.id, "phase": "home", "t0": now}, "out": []})
        u["pos"] = [u["pos"][0], u["pos"][1] + 40.0, u["pos"][2]]
        H.ships._aboard_victim(u, n)
    if "a stand" in who:
        for cell in hive["stands"]:
            if GAL.place(H, hive, who["a stand"], cell, hive["cantor"])[0] is not None:
                break
    out = {}
    month = s.clock.months_to_seconds(1)
    for how, n in who.items():
        bp = {"father": None, "t0": round(now - 4 * month, 1), "due": round(now + 5 * month, 1)}
        if how.startswith("out of the world"):
            mgr.release(n.id)
        if n.id in mgr.active:
            n.body.pregnant = dict(bp)
            d = n.d
        elif how.endswith("alone"):
            mgr.index[n.id]["preg"] = dict(bp)
            d = mgr.load_record(n.id)
        else:
            d = mgr.load_record(n.id)
            d["body"]["pregnant"] = dict(bp)
            mgr._write(d)
        since = max(float(x["t"]) for x in (d.get("ahold"), d.get("display"), d.get("placed"), d.get("taken")) if x)
        out[n.id] = (how, bp, since)
    return out


def places(H, but):
    """Where the hive has everybody but `but`: {nid: her place}."""
    out = {}
    for h in H.hives.values():
        for d in h["devices"].values():
            out.update({x: (d["id"], i) for i, x in enumerate(d["occ"]) if x and x not in but})
        for pen in h["pens"]:
            out.update({x: pen["id"] for x in pen["occ"] if x not in but})
    return out


def as_saved(data, planted):
    """{how: is she held so in the files} - read as the load will find them."""
    root = os.path.join(data, "saves", WORLD)
    hj = json.load(open(os.path.join(root, "hollow.json"), encoding="utf-8"))
    recs = {}
    for base, _, files in os.walk(root):
        for f in files:
            if f.endswith(".json") and f[:-5] in planted:
                recs[f[:-5]] = json.load(open(os.path.join(base, f), encoding="utf-8"))
    out = {}
    for nid, (how, _, _) in planted.items():
        r = recs.get(nid) or {}
        dev = next((d["kind"] for h in hj["hives"].values() for d in h["devices"].values() if nid in d["occ"]), None)
        stage = (r.get("taken") or {}).get("stage")
        ok = {"a loom and its crown": dev == "loom" and bool(r.get("crown")), "a berth": dev == "berth", "a frame": dev == "frame",
              "a dynamo": dev == "dynamo", "a pen": any(nid in p["occ"] for h in hj["hives"].values() for p in h["pens"]),
              "a cord": bool(r.get("tether")), "a stand": bool(r.get("display")), "a ship's rack": stage == "ufo",
              "loose": dev is None and not r.get("tether")}.get(how, dev is not None)
        out[how] = bool(ok and any(nid in h["captives"] for h in hj["hives"].values()))
    return out


def second_load(data, planted, was, alarm, births):
    """The save of plant() loaded: they are free, and nothing else has changed."""
    from sentient.ai import nav
    from sentient.app import App
    from sentient.core import errors
    from sentient.hollow import alien_mind as AM
    from sentient.hollow import hooks as HK
    from sentient.hollow import route as RT
    seen = len(errors._seen)
    held_so = as_saved(data, planted)
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    app.load_world(WORLD)
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    s = app.session
    s.stop()
    H, mgr, now = s.hollow, s.npcs, s.clock.t
    hive = next(iter(H.hives.values()))
    check(sorted(h for h, _, _ in planted.values()) == sorted(h for h, _ in WAYS) and all(held_so.values()),
          "an older save's pregnant captives, each held as said in the save itself: %r" % held_so)
    gate = RT.gate_spot(H, hive)
    for nid, (how, bp0, since) in planted.items():
        sm, rec = mgr.index[nid], mgr.load_record(nid)
        d = mgr.active[nid].d if nid in mgr.active else rec
        bp = mgr.active[nid].body.pregnant if nid in mgr.active else rec["body"].get("pregnant") or sm.get("preg")
        still = [k for k in ("taken", "ahold", "tether", "crown", "beam", "display") if d.get(k)] + \
            [k for k in ("ax", "taken", "pinned", "display", "tow") if sm.get(k)] + \
            [d_["id"] for d_ in hive["devices"].values() if nid in d_["occ"]] + [p["id"] for p in hive["pens"] if nid in p["occ"]] + \
            [k for k in ("captives", "orders", "moves") if nid in json.dumps(hive.get(k) or [])] + \
            [u["id"] for u in H.ships.ships.values() if nid in u["cargo"]] + [c for c, st in s.displays.stands.items() if st["occ"] == nid]
        pos = sm["pos"]
        at = math.hypot(pos[0] - gate[0], pos[2] - gate[2]) < 6.0 and not H.inside(hive, pos, RT.MINOR_PAD - 0.5) and sm["pos_valid"]
        held = now - since
        on = abs(bp["t0"] - bp0["t0"] - held) < 1.5 and abs(bp["due"] - bp0["due"] - held) < 1.5 and "paused" not in bp
        check(not HK.kept(sm) and not still and at and on,
              "%s: let go by the load, before the gate, her clock on by the %.0f s she was held%s"
              % (how, held, "" if not still and at and on else " - still %r, at %r (gate %r), %r from %r" % (still, pos, gate, bp, bp0)))
    now_at = places(H, planted)
    check(now_at == was, "everybody else is where she was saved (%d women; %r)"
          % (len(was), {k: (v, now_at.get(k)) for k, v in was.items() if now_at.get(k) != v} or "all"))
    check(abs(float(hive["alarm"]) - alarm) < 1e-9, "no alarm for it (%.3f, saved %.3f)" % (hive["alarm"], alarm))
    t0 = time.perf_counter()
    H._heal_let_go()
    ms = (time.perf_counter() - t0) * 1000.0
    check(places(H, planted) == was, "looking again changes nothing (every captive's record read in %.1f ms)" % ms)
    s, conn, ws = join(app)
    for _ in range(400):
        s._tick(0.05)
    live = [mgr.active[nid] for nid in planted if nid in mgr.active]
    back = [nid for nid in planted if HK.kept(mgr.index[nid])]
    sunk = [(n.id, n.pos) for n in live if n.id not in back and (H.inside(hive, n.pos) or nav.embedded(s.world, n.pos))]
    doing = sorted({str(getattr(getattr(mgr.brains.get(n.id), "current", None), "name", None)) for n in live if n.id not in back})
    far = max((math.hypot(n.pos[0] - gate[0], n.pos[2] - gate[2]) for n in live), default=0.0)
    check(bool(live) and not sunk, "20 s on: %d of them in the world, on their feet outside the walls, up to %.0f blocks from the gate (%s)%s"
          % (len(live), far, ", ".join(doing), " - not %r" % sunk if sunk else ""))
    if "takeable" in vars(AM):
        check(not back, "none of them is taken again (%r)" % back)
    else:
        print("SKIP none of them is taken again (alien_mind.py does not use hollow.takeable yet: WP-23's merge; %d were)" % len(back))
    carrying = [nid for nid in planted if (mgr.active[nid].body.pregnant if nid in mgr.active else
                                           (mgr.load_record(nid)["body"].get("pregnant") or mgr.index[nid].get("preg")))]
    check(mgr.stats["births"] == births and len(carrying) == len(planted),
          "no birth came of it (%d still carrying of %d)" % (len(carrying), len(planted)))
    check(len(errors._seen) == seen, "nothing went wrong on the way (%s)" % list(errors._seen)[seen:][:3])
    app.unload()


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
                       {"type", "kind", "dev", "v", "f", "occ", "pw", "st", "cfg", "lk", "g"} for d in devs)
        geo = [H.devices.tile(H.hives[H.devices.where[d["id"]]], d)["g"] for d in devs]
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
        # -- a pregnant captive of an older save is let go by the load ------------------------------------------------
        planted = plant(s)
        was, alarm, births = places(H, planted), float(next(iter(H.hives.values()))["alarm"]), mgr.stats["births"]
        app.unload()
        second_load(data, planted, was, alarm, births)
    finally:
        shutil.rmtree(data, ignore_errors=True)
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
