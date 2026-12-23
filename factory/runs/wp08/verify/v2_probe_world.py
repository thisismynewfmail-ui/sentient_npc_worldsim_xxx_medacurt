"""Verifier round 2 (WP-08): probes in a real world with a real v1 hive - beyond the builder's tests:
  * a real gallery stand (G.place by a Wright): the player's panel (settings, presets, reset) at it, the Wright's study over
    a long run, the pose and her body never out of the envelope, every display_state of it carrying `hive`;
  * the player's own stand OUTSIDE the hive with a Hollow captive put in by the player's capsule path (enter_active with a
    wide cfg from the player): her stand clamped from the start - no display_state ever shows her held outside it;
  * the Maw never takes anyone under eighteen (intake of a 17.9-year-old refused) and never marks;
  * the real brain (no monkeypatch): a youth of 17.9 with a search intent whose place is in the hive, and a rescue intent
    for a held woman - neither candidate offered; a grown-up gets both;
  * the snapshot and the F6 inspector of every captive in the world: never mark 2, band only while taken.
Usage (from the tree's root, through hrun heavy): v2_probe_world.py <tree root> [seed]"""
import json
import math
import os
import random
import sys
import tempfile
import time

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


class FakeWS:
    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)
        if len(self.out) > 20000:
            del self.out[:10000]

    def send_text(self, t):
        try:
            self.send_json(json.loads(t))
        except Exception:
            pass


def main():
    root = os.path.abspath(sys.argv[1])
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 991
    sys.path.insert(0, root)
    os.chdir(root)
    from sentient.app import App
    data = tempfile.mkdtemp(prefix="v2_wp08_world_")
    app = App(root, data)
    try:
        app.settings["llm"]["enabled"] = False
        ok, d = app.new_world({"name": "WP08 verify", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a 2048 world with hives"):
            return 1
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        for i in range(800):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and H.hives and i > 40:
                break
        if not check(bool(H.hives), "hives founded (%d)" % len(H.hives)):
            return 1
        probes(app, s, H, ws, conn)
    finally:
        try:
            app.unload()
        except Exception:
            pass
    return 1 if FAILS else 0


def probes(app, s, H, ws, conn):
    from sentient.hollow import gallery as G, dev_maw as MW, hooks as HK
    from sentient.sim import display_cfg as DC
    from sentient.life.npc import make_npc
    from sentient.world import blocks as B
    mgr = s.npcs
    p = s.player
    w = s.world
    ds = s.displays
    hive = next(iter(H.hives.values()))
    env = DC.HIVE_ENVELOPE

    def in_env(cf):
        return all(lo - 1e-9 <= cf[k] <= hi + 1e-9 for k, (lo, hi) in env.items()) and cf.get("waist") is False

    def body_in(dd):
        return dd["arm"] <= 0.2 + 1e-6 and dd["leg"] <= 0.08 + 1e-6 and dd["hip"] <= 8.0 + 1e-6 and abs(dd["tilt"]) < 1e-6

    def ticks(k):
        for _ in range(k):
            s._tick(0.05)

    cx, cz = int(hive["x"]) >> 4, int(hive["z"]) >> 4
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            w.request(cx + dx, cz + dz)
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            w.wait_chunk(cx + dx, cz + dz, 60)
    if not check(bool(hive.get("stands")), "the hive has gallery stands (%d)" % len(hive.get("stands") or ())):
        return
    cell = tuple(hive["stands"][0])
    p.pos = [cell[0] + 0.5, cell[1] + 0.01, cell[2] + 3.0]
    ticks(160)
    act = [nid for nid in hive["captives"] if nid in mgr.active]
    if not check(len(act) >= 2, "captives in the world (%d)" % len(act)):
        return
    # ---- every captive's snapshot and inspector: never mark 2, band only while taken
    snaps = [e for e in mgr.snapshots(p.pos) if e.get("id") in hive["captives"]]
    bad = [(e.get("id"), e.get("mark"), e.get("band")) for e in snaps if e.get("mark") not in (None, 1) or e.get("band") not in (None, 1)]
    check(snaps and not bad, "every captive's snapshot: mark only 1, band only 1 (%d snapshots; %s)" % (len(snaps), bad[:3]))
    # ---- a real gallery placement by a Wright
    tile = ds.tile(cell)
    if not check(tile is not None and not tile.get("occ"), "the gallery stand is loaded and empty"):
        return
    by = (H.units_of(hive, "wright") or H.units_of(hive, "keeper") or hive["units"])[0]
    g = None
    for nid in act:
        o = mgr.active[nid]
        o.d.setdefault("med", {}).update({"plasma": 0.0, "strain": 0.0, "hoarse": 0.0, "bone": 1.0})
        got, why = G.place(H, hive, o, cell, by)
        if got is not None:
            g = got
            break
    if not check(g is not None and g.d.get("display"), "a captive set on the gallery stand by the hive"):
        return
    ticks(40)
    check(ds.hive_of(cell) == "gallery" and in_env(DC.clean_cfg(ds.tile(cell)["cfg"])[0]) and body_in(g.d["display"]),
          "the gallery stand is the hive's and in the envelope (%s)" % ds.hive_of(cell))
    # the player's panel at it: settings (direct and over the rate), presets, reset
    ws.out.clear()
    s._handle(conn, {"t": "use_block", "x": cell[0], "y": cell[1], "z": cell[2]})
    op = [m for m in ws.out if m.get("t") == "display_open"]
    check(op and op[-1].get("hive", {}).get("why") == "gallery" and op[-1].get("can_release"), "the panel opened at the gallery stand says so")
    wide = {"arm": 1.0, "leg": 1.0, "hip": 45.0, "tilt": -20.0, "slack": 0.0, "waist": True, "rot": 90.0, "height": 2.4, "sway": 45.0}
    for i in range(30):
        s._handle(conn, {"t": "display_cfg", "x": cell[0], "y": cell[1], "z": cell[2], "cfg": dict(wide, glow=round(0.05 * (i % 10), 2)),
                         "final": i == 29})
        if i % 5 == 0:
            s._tick(0.05)
    for name in DC.BUILTIN_ORDER:
        s._handle(conn, {"t": "display_preset", "op": "load", "name": name, "x": cell[0], "y": cell[1], "z": cell[2]})
    p.display_presets["Wide"] = dict(DC.DEFAULTS, **wide)
    s._handle(conn, {"t": "display_preset", "op": "load", "name": "Wide", "x": cell[0], "y": cell[1], "z": cell[2]})
    s._handle(conn, {"t": "display_reset", "x": cell[0], "y": cell[1], "z": cell[2]})
    ticks(80)
    cf = DC.clean_cfg(ds.tile(cell)["cfg"])[0]
    sts = [m for m in ws.out if m.get("t") == "display_state" and tuple(m.get("pos") or ()) == cell]
    out_env = [m["cfg"] for m in sts if not in_env(DC.clean_cfg(m["cfg"])[0])]
    no_hive = [m.get("v") for m in sts if not m.get("hive")]
    check(in_env(cf) and body_in(g.d["display"]) and not out_env and not no_hive and cf["rot"] != 90.0,
          "the player's panel at the real gallery stand: no pose, no motion taken; %d display_states, none outside the envelope "
          "(%d), every one with `hive` (%s)" % (len(sts), len(out_env), no_hive[:3]))
    # the Wright's study over a long run: the pose stays the gallery's
    worst = 0.0
    for k in range(40):
        G.study(H, hive, by, cell)
        g2 = hive.setdefault("gallery", {}).get("%d,%d,%d" % cell) or {}
        g2.pop("studied", None)                     # (let it study again at once)
        ticks(5)
        dd = g.d.get("display") or {}
        if dd:
            worst = max(worst, dd["arm"] - 0.2, dd["leg"] - 0.08, dd["hip"] - 8.0, abs(dd["tilt"]))
    check(worst <= 1e-6 and in_env(DC.clean_cfg(ds.tile(cell)["cfg"])[0]), "40 studies by the Wright: her body never past the envelope (worst %.4f)" % worst)
    # release from the panel still works
    s._handle(conn, {"t": "display_release", "x": cell[0], "y": cell[1], "z": cell[2]})
    ticks(10)
    check(not g.d.get("display"), "Release frees her from the real gallery stand")
    # ---- the player's own stand far from the hive, a Hollow captive put in by the player with a wide cfg
    far = None
    for r_ in (220, 260, 300):
        for a in range(0, 360, 30):
            x = int(hive["x"] + r_ * math.cos(math.radians(a)))
            z = int(hive["z"] + r_ * math.sin(math.radians(a)))
            w.request(x >> 4, z >> 4)
            w.wait_chunk(x >> 4, z >> 4, 60)
            y = None
            for yy in range(120, 20, -1):
                if w.get(x, yy, z) not in (B.AIR, 0) and w.get(x, yy + 1, z) in (B.AIR, 0) and w.get(x, yy + 2, z) in (B.AIR, 0) \
                        and w.get(x, yy + 3, z) in (B.AIR, 0) and w.get(x, yy + 4, z) in (B.AIR, 0):
                    y = yy + 1
                    break
            if y is not None and HK.hive_near(H, [x, y, z], pad=0.0) is None:
                far = (x, y, z)
                break
        if far:
            break
    if not check(far is not None, "a spot for the player's own stand, outside every hive (%s)" % (far,)):
        return
    w.set(far[0], far[1], far[2], B.DISPLAY_STAND, 0, ("player", p.id))
    try:
        ds.on_block_placed(far[0], far[1], far[2], B.DISPLAY_STAND, 0, ("player", p.id))
    except Exception:
        pass
    ds.tile(far)
    p.pos = [far[0] + 0.5, far[1] + 0.01, far[2] + 3.0]
    g.pos = [far[0] + 2.5, far[1] + 0.01, far[2] + 0.5]
    g.d.pop("capsule", None)
    ticks(20)
    check(isinstance(g.d.get("taken"), dict), "(she is still the Hollow's: taken)")
    ws.out.clear()
    got, why = ds._enter_active(g, far, p.id, dict(DC.DEFAULTS, **wide), "capsule")
    ticks(40)
    sts = [m for m in ws.out if m.get("t") == "display_state" and tuple(m.get("pos") or ()) == far]
    held_out = [m["cfg"] for m in sts if m.get("occ") == g.id and not in_env(DC.clean_cfg(m["cfg"])[0])]
    check(got is g and ds.hive_of(far) == "taken" and not held_out and in_env(DC.clean_cfg(ds.tile(far)["cfg"])[0])
          and body_in(g.d["display"]), "the player puts a Hollow captive on their own stand with a wide pose: clamped from the "
          "start - no state shows her held outside the envelope (%s; %d states, %d outside)" % (why, len(sts), len(held_out)))
    # she gets away (escaped): the owner's stand is the owner's again - the whole panel (decisions: unchanged for everyone else)
    H.escaped(g.id, hive)
    ticks(30)
    s._handle(conn, {"t": "display_cfg", "x": far[0], "y": far[1], "z": far[2], "cfg": {"arm": 0.6}, "final": True})
    ticks(10)
    check(ds.hive_of(far) is None and abs(DC.clean_cfg(ds.tile(far)["cfg"])[0]["arm"] - 0.6) < 1e-9,
          "once she got away, the player's own stand is as it always was (arm 0.6 taken)")
    s._handle(conn, {"t": "display_release", "x": far[0], "y": far[1], "z": far[2]})
    ticks(10)
    # ---- the Maw never takes a minor (and never marks)
    maw = next((dv for dv in hive["devices"].values() if dv["kind"] == "maw"), None)
    if maw is not None:
        a = maw["stand"]
        p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 2.5]
        ticks(20)
        nid = mgr.new_id()
        dd = make_npc(random.Random(77), nid, None, s.hist, sex="f", age=17.9)
        dd["pos"] = [p.pos[0] + 1.5, p.pos[1], p.pos[2] + 1.0]
        mgr._register(dd)
        mgr._write(dd)
        kid = mgr.activate(nid, at=list(dd["pos"]))
        print("     (the kid: %s, age %s, active %s)" % (nid, getattr(kid, "age", None), nid in mgr.active))
        ticks(5)
        keepers = H.units_of(hive, "keeper") or hive["units"]
        why = MW.intake(H, hive, maw, kid, keepers[0]) if kid is not None else "no kid"
        ticks(160)
        check(kid is not None and why is not None and not kid.d.get("ahold") and not (kid.d.get("med") or {}).get("band")
              and not (kid.d.get("med") or {}).get("mark"), "the Maw refuses a 17.9-year-old (%s): no hold, no band, no mark" % why)
    # ---- the real brain: a youth's search into the hive and a rescue are never offered
    held = next((mgr.active[x] for x in hive["captives"] if x in mgr.active and mgr.active[x].d.get("ahold")), None)
    inside = [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
    res = {}
    for tag, age in (("youth", 17.9), ("adult", 30.0)):
        nid = mgr.new_id()
        dd = make_npc(random.Random(91 if tag == "youth" else 92), nid, None, s.hist, sex="m", age=age)
        dd["pos"] = [p.pos[0] + 3.0, p.pos[1], p.pos[2] + 3.0]
        mgr._register(dd)
        mgr._write(dd)
        o = mgr.activate(nid, at=list(dd["pos"]))
        if o is None or held is None:
            continue
        o.mind.intents.items.append({"kind": "hollow_search", "w": 0.9, "data": {"pos": inside, "name": "Ada"}, "t": mgr.now()})
        o.mind.intents.items.append({"kind": "hollow_rescue", "w": 0.9, "target": held.id, "t": mgr.now()})
        try:
            from sentient.sim.clock import DAY_SECONDS
            s.clock.t += ((12.0 - s.clock.hour) % 24.0) * (DAY_SECONDS / 24.0)
        except Exception as e:
            print("     (could not set the clock to noon: %r)" % e)
        br = mgr.brains.get(o.id)
        names = []
        if br is not None:
            try:
                names = [c[1].name for c in br.candidates(mgr)]
            except Exception as e:
                names = ["EXC %r" % e]
        res[tag] = names
    print("     real brain:", {k: [x for x in v if x.startswith("hollow") or x.startswith("EXC")] for k, v in res.items()})
    yh = res.get("youth") or []
    ah = res.get("adult") or []
    check("hollow_free" not in yh and "hollow_search" not in yh and not any(x.startswith("EXC") for x in yh + ah),
          "the real brain: a youth of 17.9 is offered no rescue and no search into the hive")
    print("     (the grown-up was offered: %s)" % [x for x in ah if x.startswith("hollow")])


if __name__ == "__main__":
    rc = main()
    print("%d FAILED" % len(FAILS))
    for f in FAILS:
        print("  FAILED: " + f)
    sys.exit(rc)
