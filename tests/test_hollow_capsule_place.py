"""Creative mode's J at one of the Hollow's devices (docs/hollow.md, "the player's door"): the canister's person into
a free place in it, checked end to end on the server through the same messages the browser sends.

  1. creative mode on; an adult woman caught in a capsule (J on her) is put into a working device by J at it
     (op "hdev"): the device holds her (ahold, its place, the index mirror), she runs the held action, the browser
     hears of it (fx hollow_hold), the canister is empty and sent after;
  2. a second capsule at the full device is refused ("no free place") and the canister keeps her;
  3. the panel's "free" lets the first one out (the verb guard's way: the panel opened, the verb offered, the act
     passed on): out of the device, set down beside it, her record knows it;
  4. the second one goes in then;
  5. a device that holds nobody (a fixture) refuses with a word and the canister keeps her;
  6. a man and a child in a capsule are refused by a working device (the hard rules) and stay in the canister;
  7. no errors anywhere.

    python tests/test_hollow_capsule_place.py [seed]
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)


class FakeWS:
    """A browser that keeps what it is sent - broadcasts too (fx, capsules, notify come as text)."""
    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)

    def send_text(self, t):
        try:
            self.sent.append(json.loads(t))
        except ValueError:
            pass
        if len(self.sent) > 8000:
            del self.sent[:4000]


def join(app, around=5):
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


def ticks(s, n):
    for _ in range(n):
        s._tick(0.05)


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.life.npc import make_npc
    rng = random.Random(seed)
    data = tempfile.mkdtemp(prefix="hollow_capsule_")
    t0 = time.time()
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "CapsulePlace", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(not app.job.get("error"), "the world was made (%s)" % app.job.get("error"))
        s, conn, ws = join(app)
        H, mgr, p = s.hollow, s.npcs, s.player
        for i in range(800):
            s._tick(0.05)
            if H.rolled and H.hives and i > 40:
                break
        check(bool(H.hives), "the world has hives (%d)" % len(H.hives))
        if not H.hives:
            return 1
        hive = max(H.hives.values(), key=lambda h: len(h.get("devices") or ()))
        p.pos = [hive["x"] + 0.5, hive["y"] + 1.0, hive["z"] + 0.5]
        ticks(s, 200)

        def device_with_room(kinds=None):
            for dev in (hive.get("devices") or {}).values():
                k = D.KINDS.get(dev["kind"])
                if k is None:
                    continue
                if kinds is not None and dev["kind"] not in kinds:
                    continue
                if k.holds and H.devices.free_slot(dev) is not None:
                    return dev
            return None

        def fixture_device():
            for dev in (hive.get("devices") or {}).values():
                k = D.KINDS.get(dev["kind"])
                if k is not None and not k.holds:
                    return dev
            return None

        from sentient.hollow import devices as D
        from sentient.hollow import target_ok

        dev = device_with_room(("frame", "loom", "dynamo", "cocoon", "memory", "organ", "echo", "berth", "cradle"))
        check(dev is not None, "a device with a free place (%s)" % (dev and dev["kind"]))
        fix = fixture_device()
        check(fix is not None, "a device that holds nobody (%s)" % (fix and fix["kind"]))
        if dev is None or fix is None:
            return 1
        p.pos = [dev["a"][0] + 2.5, dev["a"][1], dev["a"][2] + 0.5]      # (within the panel's reach of the anchor)
        near = [((int(p.pos[0]) >> 4) + dx, (int(p.pos[2]) >> 4) + dz) for dx in (-1, 0, 1) for dz in (-1, 0, 1)]
        for c in near:
            s.world.request(*c)
        for c in near:
            s.world.wait_chunk(c[0], c[1], 60)                           # (nobody comes into the world where the ground is not there yet)
        s._handle(conn, {"t": "creative", "on": True})
        check(p.gamemode == "creative", "creative mode on")

        def person(sex, age):
            """An adult woman (or a man, or a child) brought into the world beside the player: made fresh, then
            activated the way the holds test does it - the first candidate the world will take."""
            made = []
            for _ in range(6):
                nid = mgr.new_id()
                d = make_npc(rng, nid, None, s.hist, sex=sex, age=float(age))
                mgr._register(d)
                mgr._write(d)
                made.append(nid)
            for nid in made:
                n = mgr.activate(nid, at=[p.pos[0] - 1.5, p.pos[1], p.pos[2]])
                if n is not None:
                    return n
            check(False, "%s %s comes into the world" % (sex, age))
            return None

        def capture(n):
            ws.sent.clear()
            here = list(p.pos)
            if math.dist(n.pos, p.pos) > 10:      # (set down outside the hive's ground: the player goes there for them, and back)
                p.pos = list(n.pos)
            s._handle(conn, {"t": "capsule", "op": "capture", "id": n.id})
            p.pos = here
            check(any(c["id"] == n.id for c in p.capsules), "%s is in a capsule" % n.d.get("first", n.id))

        def j_at(cell, nid, expect=None):
            ws.sent.clear()
            s._handle(conn, {"t": "capsule", "op": "hdev", "x": cell[0], "y": cell[1], "z": cell[2], "id": nid})
            notes = [m for m in ws.sent if m.get("t") == "notify"]
            if expect is not None:
                check(any(expect in (m.get("text") or "") for m in notes), "J there says: %s (%s)"
                      % (expect, [m.get("text") for m in notes][:2]))
            return notes

        # ---------------------------------------------------------------- 1. the canister's person into the device
        w1 = person("f", 31.0)
        if w1 is None:
            return 1
        capture(w1)
        ws.sent.clear()
        s._handle(conn, {"t": "capsule", "op": "hdev", "x": dev["a"][0], "y": dev["a"][1], "z": dev["a"][2], "id": w1.id})
        w1 = mgr.active.get(w1.id) or w1        # the J put brought her into the world as a fresh object
        slot = next((i for i, o in enumerate(dev["occ"]) if o == w1.id), None)
        check(slot is not None and (w1.d.get("ahold") or {}).get("dev") == dev["id"],
              "J at the device puts her in (ahold, its place %s)" % slot)
        check(not any(c["id"] == w1.id for c in p.capsules), "the canister is empty now")
        check(any(m.get("t") == "capsules" for m in ws.sent), "the canister is sent after")
        check(any(m.get("t") == "fx" and m.get("kind") == "hollow_hold" and m.get("id") == w1.id for m in ws.sent),
              "the browser hears of it (fx hollow_hold)")
        sm = mgr.index.get(w1.id)
        check(sm is not None and sm.get("ax") == "captive" and sm.get("pinned"), "the index mirror knows she is held")
        ticks(s, 40)
        br = mgr.brains.get(w1.id)
        check(br is not None and br.current is not None and br.current.name == "hollow_held",
              "she runs the held action (%s)" % (br.current.name if br and br.current else None))
        check(math.dist(w1.pos, (w1.d["ahold"]["at"][0], w1.d["ahold"]["at"][1], w1.d["ahold"]["at"][2])) < 0.05,
              "pinned exactly where the device holds her")

        # ---------------------------------------------------------------- 2. a full device refuses, the canister keeps her
        w2 = person("f", 28.0)
        if w2 is None:
            return 1
        capture(w2)
        j_at(dev["a"], w2.id, expect="no free place")
        check(any(c["id"] == w2.id for c in p.capsules), "she stays in the canister")

        # ---------------------------------------------------------------- 3. the panel's free lets the first one out
        ws.sent.clear()
        s._handle(conn, {"t": "hdev_open", "pos": list(dev["a"]), "focus": slot, "tab": "held"})
        op = [m for m in ws.sent if m.get("t") == "hdev_open"]
        off = H.devices.offers.get(id(conn))             # (panel v2: the offers of the view it sent - her place, Held)
        check(bool(op) and op[-1].get("pv") == 2 and ("free", slot) in getattr(off, "entries", {})
              and ((op[-1].get("vals") or {}).get("a.free") or {}).get("en") is True, "the panel offers to free her")
        s._handle(conn, {"t": "hdev_act", "pos": list(dev["a"]), "a": "free", "slot": slot})
        check(not w1.d.get("ahold") and dev["occ"][slot] is None, "freed: out of the device, which is empty again")

        # ---------------------------------------------------------------- 4. the second one goes in
        j_at(dev["a"], w2.id)
        w2 = mgr.active.get(w2.id) or w2        # the J put brought her into the world as a fresh object
        slot2 = next((i for i, o in enumerate(dev["occ"]) if o == w2.id), None)
        check(slot2 is not None and (w2.d.get("ahold") or {}).get("dev") == dev["id"]
              and not any(c["id"] == w2.id for c in p.capsules), "the second one is in and out of the canister")

        # ---------------------------------------------------------------- 5. a fixture refuses
        capture(w2)
        j_at(fix["a"], w2.id, expect="holds nobody")
        check(any(c["id"] == w2.id for c in p.capsules), "the canister keeps her")

        # ---------------------------------------------------------------- 6. the hard rules
        man = person("m", 30.0)
        if man is not None:
            capture(man)
            j_at(dev["a"], man.id, expect="adult women only")
            check(any(c["id"] == man.id for c in p.capsules), "the canister keeps him")
        child = person("f", 17.0)
        if child is not None:
            check(H.inside(hive, dev["a"]) and not H.inside(hive, child.pos), "nobody under age stands in a hive: brought to the "
                  "device's side, she is set down %.0f m off, outside it" % math.dist(child.pos, dev["a"]))
            capture(child)
            j_at(dev["a"], child.id, expect="adult women only")
            check(any(c["id"] == child.id for c in p.capsules), "the canister keeps her")

        # ---------------------------------------------------------------- 7. errors
        for sig in errors._seen:
            print("     error:", sig)
        check(not errors._seen, "no errors anywhere")
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
    print("%d check(s) failed" % len(FAILS) if FAILS else "all checks passed", "(%.0f s)" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
