"""Verifier probes for WP-08's E2 guard (the Hollow's Display Stands) beyond what tests/test_display_stand.py checks:
junk patches, the rate-limited (pending) path, a custom preset with an extreme pose, a preset saved at a hive stand,
reset, a pending patch queued before the stand became the hive's, an empty stand inside a hive's extent, and the
broadcast states after a clamp.  Usage (through hrun, from the tree's root): probe_stands.py <tree root> [seed]"""
import math
import os
import sys
import tempfile

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    root = os.path.abspath(sys.argv[1])
    seed = int(sys.argv[2]) if len(sys.argv) > 2 else 777
    sys.path.insert(0, root)
    sys.path.insert(0, os.path.join(root, "tests"))
    os.chdir(root)
    import test_display_stand as T

    data = tempfile.mkdtemp(prefix="v_display_")
    T.X.data = data
    T.X.app = None
    rc = 2
    try:
        ok = T.setup(seed, data) is not None
        if ok:
            T.X.s._handle(T.X.conn, {"t": "creative", "on": True})
            ok = T.X.p.gamemode == "creative" and bool(T.mind_ground())
        if ok:
            probes(T)
            rc = 1 if FAILS else 0
        print("%d FAILED" % len(FAILS))
        for f in FAILS:
            print("  FAILED: " + f)
    finally:
        try:
            if T.X.app is not None and T.X.app.session is not None:
                T.X.app.unload()
        except Exception:
            pass
    return rc


def probes(T):
    from sentient.sim import display_cfg as DC
    from sentient.world import blocks as B
    X = T.X
    p, w, ds, s, conn, ws, mgr = X.p, X.w, X.ds, X.s, X.conn, X.ws, X.mgr
    T.late_morning()
    c = (X.M1[0] + 16, X.gy, X.M1[2] + 14)
    w.set(c[0], c[1], c[2], B.DISPLAY_STAND, 0, X.cause)
    ds.on_block_placed(c[0], c[1], c[2], B.DISPLAY_STAND, 0, X.cause)
    ds.tile(c)
    o = T.use(next(iter(T.adults(k=20)), None))
    n = T.catch_put(o, c) if o is not None else None
    if not check(n is not None and n.d.get("display"), "someone held at a stand"):
        return
    env = DC.HIVE_ENVELOPE

    def in_env(cf):
        return all(lo - 1e-9 <= cf[k] <= hi + 1e-9 for k, (lo, hi) in env.items()) and cf["waist"] is False

    def body_in(d):
        return d["arm"] <= 0.2 + 1e-6 and d["leg"] <= 0.08 + 1e-6 and d["hip"] <= 8.0 + 1e-6 and abs(d["tilt"]) < 1e-6

    T.stand_at(c)
    T.tk(10)
    n.d["taken"] = {"hive": "hx", "stage": "gallery", "stand": list(c)}
    T.tk(40)
    check(ds.hive_of(c) == "taken" and in_env(T.tcfg(c)), "the stand is the hive's and in the envelope (%s)" % ds.hive_of(c))

    # P1: junk patches (wrong types, NaN, inf, None, lists, nested, non-dicts, unknown keys) - never an exception, the pose
    # never out of the envelope
    junk = [{"arm": float("nan")}, {"arm": float("inf"), "leg": -float("inf")}, {"arm": "1.0", "leg": "0.9"}, {"hip": [45]},
            {"tilt": None, "slack": {"x": 1}}, {"waist": "true"}, {"waist": 1}, {"cuffs": 7}, {"color": 5, "arm": 1},
            {"arm": 10 ** 400 if False else 1e308, "leg": 1e308}, {"zzz": 1, "arm": 1.0}, "arm=1", None, [1, 2], 7,
            {"cfg": {"arm": 1.0}}, {k: 1.0 for k in DC.KEYS}]
    raised = []
    for j in junk:
        try:
            s._handle(conn, {"t": "display_cfg", "x": c[0], "y": c[1], "z": c[2], "cfg": j, "final": True})
            s._handle(conn, {"t": "display_preset", "op": "load", "name": j, "x": c[0], "y": c[1], "z": c[2]})
        except Exception as e:                                 # (the session's own handler may catch; either way: none)
            raised.append((repr(j)[:40], repr(e)[:60]))
        b = ds.bucket.get(c)
        if b is not None:
            b[0] = 6.0
    T.tk(40)
    d = n.d["display"]
    check(not raised and in_env(T.tcfg(c)) and body_in(d), "junk patches: no exception (%s), the tile in the envelope (%s), "
          "her body in it (arm %.2f leg %.2f hip %.1f tilt %.1f)" % (raised[:2], {k: T.tcfg(c).get(k) for k in env},
                                                                     d["arm"], d["leg"], d["hip"], d["tilt"]))

    # P2: over the rate (the newest patch waits in pending and step() applies it): still the field's look only
    ws.out.clear()
    b = ds.bucket.get(c)
    if b is not None:
        b[0], b[1] = 0.0, ds._tt()
    for i in range(10):
        T.send_cfg(c, {"arm": 1.0, "leg": 1.0, "hip": 45.0, "tilt": -20.0, "slack": 0.0, "waist": True, "glow": round(0.1 + i * 0.05, 2)},
                   final=(i == 9))
    pend = dict((ds.pending.get(c) or {}).get("patch") or {})
    T.tk(40)
    cf = T.tcfg(c)
    check(bool(pend) and "arm" in pend and in_env(cf) and abs(cf["glow"] - 0.55) < 1e-9 and body_in(n.d["display"]),
          "over the rate: the queued patch (%s keys) flushed - glow %.2f taken, the pose still in the envelope" % (len(pend), cf["glow"]))

    # P3: a preset of the player's own with an extreme pose (saved at their own stand earlier), loaded here: field only
    p.display_presets["Wide open"] = dict(DC.DEFAULTS, arm=1.0, leg=1.0, hip=45.0, tilt=-20.0, slack=0.0, waist=True,
                                          rot=90.0, height=2.4, color="#123456")
    b0 = dict(T.tcfg(c))
    ws.out.clear()
    s._handle(conn, {"t": "display_preset", "op": "load", "name": "Wide open", "x": c[0], "y": c[1], "z": c[2]})
    T.tk(40)
    cf = T.tcfg(c)
    moved = [k for k in DC.KEYS if cf[k] != b0[k]]
    check(set(moved) <= set(DC.FIELD_KEYS) and cf["color"] == "#123456" and in_env(cf) and body_in(n.d["display"])
          and any("keeps her pose" in x for x in ws.notes()),
          "the player's own extreme preset at the hive's stand: its look only (%s), a word why" % moved)

    # P4: a preset saved at the hive's stand holds the pose as the hive keeps it (nothing wider)
    s._handle(conn, {"t": "display_preset", "op": "save", "name": "Here", "x": c[0], "y": c[1], "z": c[2]})
    check(in_env(p.display_presets.get("Here") or {"arm": 9}), "a preset saved at the hive's stand is the clamped pose")

    # P5: a patch queued while the stand was the owner's, flushed after she became the hive's: filtered at the flush
    n.d.pop("taken", None)
    T.tk(40)
    check(ds.hive_of(c) is None, "(the stand is the owner's again)")
    T.send_cfg(c, {"glow": 0.4})                          # (a bucket for this stand now: emptied below, its clock now)
    b = ds.bucket.get(c)
    b[0], b[1] = 0.0, ds._tt()
    T.send_cfg(c, {"arm": 0.95, "leg": 0.7, "hip": 35.0}, final=True)
    queued = c in ds.pending
    n.d["taken"] = {"hive": "hx", "stage": "gallery", "stand": list(c)}
    T.tk(60)
    check(queued and in_env(T.tcfg(c)) and body_in(n.d["display"]),
          "a pose queued while the stand was the owner's, flushed once she is the hive's: refused at the flush (queued %s; arm %.2f)"
          % (queued, T.tcfg(c)["arm"]))

    # P6: every display_state broadcast after the clamp says the stand is the hive's
    ws.out.clear()
    T.send_cfg(c, {"color": "#00ff00"})
    T.tk(5)
    sts = [m for m in ws.of("display_state") if tuple(m.get("pos") or ()) == tuple(c)]
    check(sts and all(m.get("hive") for m in sts) and all(in_env(m["cfg"]) for m in sts),
          "every display_state of the hive's stand carries hive and a pose in the envelope (%d)" % len(sts))

    # P7: an empty stand inside a hive's extent: the player's pose refused, the tile clamped
    c2 = (c[0] + 6, c[1], c[2])
    w.set(c2[0], c2[1], c2[2], B.DISPLAY_STAND, 0, X.cause)
    ds.on_block_placed(c2[0], c2[1], c2[2], B.DISPLAY_STAND, 0, X.cause)
    ds.tile(c2)
    H = s.hollow
    fake = {"id": "hx-v", "name": "a test hive", "x": c2[0] + 0.5, "z": c2[2] + 0.5, "y": c2[1], "dead": False, "stands": [],
            "bounds": [c2[0] - 3, c2[2] - 3, c2[0] + 3, c2[2] + 3]}
    try:
        H.hives[fake["id"]] = fake
        T.stand_at(c2)
        b = ds.bucket.get(c2)
        if b is not None:
            b[0] = 6.0
        T.send_cfg(c2, {"arm": 1.0, "leg": 1.0, "hip": 45.0, "tilt": 20.0, "veil": 0.9})
        cf2 = T.tcfg(c2)
        why2 = ds.hive_of(c2)
    finally:
        H.hives.pop(fake["id"], None)
    check(why2 == "hive" and in_env(cf2) and cf2["veil"] == 0.9, "an empty stand in a hive's extent: the look taken, the pose "
          "refused and clamped (arm %.2f, veil %.2f)" % (cf2["arm"], cf2["veil"]))
    T.stand_at(c)
    s._handle(conn, {"t": "display_release", "x": c[0], "y": c[1], "z": c[2]})
    check(not n.d.get("display"), "Release frees her")
    n.d.pop("taken", None)


if __name__ == "__main__":
    sys.exit(main())
