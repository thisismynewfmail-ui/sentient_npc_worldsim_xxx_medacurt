"""Probe 14: junk inside a saved move that is otherwise valid (its woman and device real): legs that are not dicts.
(a) the moves message; (b) she comes into the world before it lands (moves() -> _to_order); (c) it comes due and lands.
Does anything raise, and does the rest of the beat (the I/O queue, the sweep) still run?  Run from the worktree root."""
import os
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import test_hollow_background as T          # noqa: E402
from sentient.hollow import background as BG  # noqa: E402
from sentient.hollow import beat2           # noqa: E402
from sentient.core import errors            # noqa: E402

T.register()
try:
    H, hive, ids = T.small_hive(n=30, kinds=T.EQ_KINDS, extra=T.EQ_EXTRA)
    devs = hive["devices"]
    spare = sorted(d for d in devs if ":cradle:8" in d)
    w = [o for o in sorted(H.devices.devices_of(hive, "frame"), key=lambda d: d["id"])[0]["occ"] if o][0]
    m = BG.move(H, hive, w, spare[0], why="p14", now=H.now())
    m["legs"] = [1, "x", None]                    # (junk where a save could hold it)
    col = BG._column(hive, 1)
    H.s.player.pos = [col[0], col[1] + 0.5, col[2]]
    try:
        print("(a) moves_msg:", BG.moves_msg(H, hive, H.now()))
    except Exception as e:
        print("(a) moves_msg RAISED %s: %s" % (type(e).__name__, e))
    # (b) she comes into the world: moves() converts the move into an order with the legs left
    n0 = len(errors._seen)
    T.activate(H, w)
    ran = []
    BG.io(H, hive, ("p14", 1), lambda: ran.append(1) or (0, 0), loads=0, writes=0)
    try:
        BG.moves(H, hive, H.now())
        print("(b) moves() ok; order:", [o for o in hive.get("orders") or () if o.get("id") == w])
    except Exception as e:
        print("(b) moves() RAISED %s: %s - the queued operation ran: %s" % (type(e).__name__, e, bool(ran)))
    # through the beat's guard
    H.s.clock.t += 1.0
    with T.Frozen():
        beat2.run(H, hive, 1.0, H.now())
    print("(b) through beat2.run: errors reported %d; queued operation ran: %s; move still pending: %s"
          % (len(errors._seen) - n0, bool(ran), BG.pending(hive, w) is not None))
    for k in list(errors._seen)[n0:][:3]:
        print("    reported:", k)
finally:
    T.forget()
