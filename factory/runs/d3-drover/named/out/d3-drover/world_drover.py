"""The Drover's Ring in a real session: one ring stood in the hive the player is at, women moved onto it from the hive's own places,
90 real seconds (40x clock none: the game's own), then the way out by hand, then the player leaves and comes back."""
import os, sys, time, tempfile, math, shutil
T = os.getcwd(); sys.path[:0] = [T, T + "/tests"]
import hollowstand as HS
from sentient.app import App
from sentient.core import errors
from sentient.hollow import devices as HD
bad = []
def check(ok, w):
    print(("ok   " if ok else "FAIL ") + w, flush=True); ok or bad.append(w); return ok
class WS:
    def __init__(self): self.out = []
    def send_json(self, m): self.out.append(m)
    def send_text(self, t): pass
def main():
    data = tempfile.mkdtemp(prefix="drv_world_"); app = App(T, data)
    app.settings["llm"]["enabled"] = False
    app.new_world({"name": "Hollow", "seed": 4242, "size": 2048, "party": False, "world": {"hollow": "always"}})
    while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
    s = app.session; s.stop(); conn = app.connect(WS()); s._handle(conn, {"t": "join"}); H = s.hollow
    for i in range(600):
        s._tick(0.05)
        if H.rolled and not getattr(H, "_found_q", None) and i > 50: break
    check(bool(H.hives), "the world grew hives (%d)" % len(H.hives))
    hive = max(H.hives.values(), key=lambda h: H.devices.held_count(h)); p = s.player
    p.pos = [hive["x"] + 0.5, hive["y"] - 14.0, hive["z"] + 0.5]
    w = s.world; cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-5, 6):
        for dz in range(-5, 6): w.request(cx + dx, cz + dz)
    for dx in range(-5, 6):
        for dz in range(-5, 6): w.wait_chunk(cx + dx, cz + dz, 60)
    for _ in range(200): s._tick(0.05)
    D = H.devices
    dev = HS.device(H, hive, "drover", deck=1, i=901, a=[int(hive["x"]), int(hive["y"]) - 14, int(hive["z"])])
    k = HD.KINDS["drover"]
    from sentient.world import blocks as B
    w.set(dev["a"][0], dev["a"][1], dev["a"][2], B.HOLLOW_DEVICE["drover"])
    print("     block there:", w.get(*dev["a"]) == B.HOLLOW_DEVICE["drover"])
    e0 = dict(errors.counts())
    held = [n for n in s.npcs.active.values() if n.d.get("ahold")]
    print("     held near: %d, others active: %d" % (len(held), len(s.npcs.active)))
    pick = [n for n in held if n.body.alive and n.age >= 18][:6]
    for n in pick:
        n.body.energy = 0.8; n.d.setdefault("med", {})["tone"] = 0.4
        r = D.transfer(n, dev["id"])
    print("     on the ring:", [o for o in dev["occ"]])
    on = [n for n in pick if n.id in dev["occ"]]
    check(len(on) >= 3, "women stand at %d arms" % len(on))
    a0, t0, g0 = dev["st"]["a"], [n.d["med"]["tone"] for n in on], H.now()
    modes, far, slow, c0 = {}, 0.0, [], time.process_time()
    for i in range(1800):
        s._tick(0.05)
        for n in on:
            ah = n.d.get("ahold")
            if ah and ah.get("dev") == dev["id"]:
                m = (getattr(n, "ahold_rt", None) or {}).get("cm"); modes[m] = modes.get(m, 0) + 1
                q, _ = k.body_at(dev, ah["slot"], n); far = max(far, math.dist(q, n.pos) if i > 5 else 0)
    print("     90 s real, %.2f game hours, %.1f ms a tick, w %.3f, st %s" % ((H.now() - g0) / 50.0, (time.process_time() - c0) / 1800 * 1e3, dev["st"]["w"], dev["st"]))
    check(dev["st"]["a"] != a0, "the boom turns (%.2f -> %.2f)" % (a0, dev["st"]["a"]))
    t1 = [n.d["med"]["tone"] for n in on]
    check(all(b >= a for a, b in zip(t0, t1)) and max(b - a for a, b in zip(t0, t1)) > 0, "walking gives tone (%s -> %s)" % ([round(x, 3) for x in t0], [round(x, 3) for x in t1]))
    check(set(modes) & {"walk", "sit", "look", "whisper", "slump"} and len(modes) >= 2, "her mind has modes of its own here (%s)" % modes)
    check(far < 1.95, "every woman is where the round has brought her, but for one second of her walk and the step to the kerb (%.2f m at most)" % far)
    try:
        m = []
        pass
    except Exception as e: print("     (messages: %r)" % e)
    lab = [D.free_slot_by(hive, dev, i, "player", conn) for i, o in enumerate(list(dev["occ"])) if o][:1]
    print("     freed one:", lab, dev["occ"])
    p.pos[0] += 900.0
    for _ in range(600): s._tick(0.05)
    p.pos[0] -= 900.0
    for _ in range(400): s._tick(0.05)
    check(len(dev["st"]["rest"]) == 6, "after half a minute away and back: whole (%s, %s)" % (dev["occ"], dev["st"]))
    e1 = dict(errors.counts()); new = {a: b for a, b in e1.items() if b != e0.get(a, 0)}
    check(not new, "no error reported (%s)" % new)
    shutil.rmtree(data, ignore_errors=True)
    print("ALL OK" if not bad else "%d FAILED" % len(bad)); os._exit(bool(bad))

if __name__ == '__main__':
    main()
