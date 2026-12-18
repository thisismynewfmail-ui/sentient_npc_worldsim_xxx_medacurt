"""Probe 16: a pending move FROM a pen (the allocator's most common move: a woman waiting in a pen to a device) - the
suite moves women only between devices.  Legs from the pen's door, the ETA, the landing: out of the pen's list, in the
device, her clock in it from the ETA; and a released (loose) woman whose move was planned while she was held.
Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
import hollowstand as HS                    # noqa: E402
from sentient.hollow import background as BG  # noqa: E402

T.register()
try:
    # 40 women for a hive whose kinds hold fewer: the rest wait in the pens
    H, hive, ids = T.small_hive(n=40, kinds=("berth",), extra=(("bx_press", 2), ("bx_press", 2)))
    penned = [nid for nid in ids if not T.where(H, nid)]
    pens = [p for p in hive["pens"] if p.get("occ")]
    print("women in pens: %d (%s)" % (len(penned), [(p["id"], len(p["occ"])) for p in pens][:3]))
    if not penned:
        raise SystemExit("no penned woman to move")
    w = penned[0]
    tk = H.s.npcs.index[w].get("taken")
    print("her taken record:", tk)
    press = sorted(d for d in hive["devices"] if ":bx_press:8" in d)[0]
    t0 = H.now()
    m = BG.move(H, hive, w, press, why="p16", now=t0)
    print("move:", {k: m[k] for k in ("to", "slot", "eta", "from")} if isinstance(m, dict) else m,
          "legs from", (m["legs"][0]["from"] if isinstance(m, dict) else None))
    T.Bx.LOG.clear()
    with T.Frozen():
        HS.run(H, hive, (m["eta"] - t0) + 3.0, dt=1.0)
    BG.flush(H, hive, H.now())
    in_pen = any(w in (p.get("occ") or ()) for p in hive["pens"])
    spans = sorted(T.Bx.LOG.get(w, ()))
    print("landed: in %s; still in a pen's list: %s; her first span in the press starts at the ETA: %s (%s)"
          % (T.where(H, w), in_pen, bool(spans) and abs(spans[0][0] - m["eta"]) < 1e-6, spans[:1]))
    # a woman released (let go, loose) after her move was planned: does the stale move put her back?
    other = [d for d in sorted(H.devices.devices_of(hive, "berth"), key=lambda d: d["id"]) if any(d["occ"])][0]
    v = [o for o in other["occ"] if o][0]
    press2 = sorted(d for d in hive["devices"] if ":bx_press:8" in d)[1]
    m2 = BG.move(H, hive, v, press2, why="p16", now=H.now())
    H.devices.release_record(v, "freed", by="player")
    print("released: stage %s, held at %s" % ((H.s.npcs.index[v].get("taken") or {}).get("stage"), T.where(H, v)))
    with T.Frozen():
        HS.run(H, hive, (m2["eta"] - H.now()) + 3.0, dt=1.0)
    print("after her stale move's ETA: stage %s, held at %s, pending %s"
          % ((H.s.npcs.index[v].get("taken") or {}).get("stage"), T.where(H, v), BG.pending(hive, v) is not None))
finally:
    T.forget()
