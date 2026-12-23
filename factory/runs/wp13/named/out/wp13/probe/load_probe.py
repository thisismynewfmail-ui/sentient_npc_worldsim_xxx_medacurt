"""Scratch: load a save dir with the current worktree's code, tick, and report what came back and every error."""
import json, os, shutil, sys, tempfile, time
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True


class FakeWS:
    def __init__(self): self.sent = []
    def send_json(self, m): self.sent.append(m); del self.sent[:-200]
    def send_text(self, t): pass


def main():
    src = sys.argv[1]
    from sentient.app import App
    from sentient.core import errors
    data = tempfile.mkdtemp(prefix="probe_")
    shutil.copytree(src, os.path.join(data, "saves", "SaveV1"))
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0
    t0 = time.time()
    app.load_world("SaveV1")
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.1)
    print("load", app.job.get("error"), round(time.time() - t0, 1), "s")
    s = app.session
    s.stop()
    conn = app.connect(FakeWS())
    s._handle(conn, {"t": "join", "mature": True})
    p = s.player
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            s.world.request(cx + dx, cz + dz)
    for dx in range(-3, 4):
        for dz in range(-3, 4):
            s.world.wait_chunk(cx + dx, cz + dz, 60)
    for i in range(400):
        s._tick(0.05)
    H = s.hollow
    print("hives", {h: (hv.get("gen"), len(hv["devices"]), len(hv.get("captives") or ())) for h, hv in H.hives.items()})
    held = sum(1 for hv in H.hives.values() for d in hv["devices"].values() for o in d["occ"] if o)
    live = sum(1 for n in s.npcs.active.values() if n.d.get("ahold"))
    print("held", held, "live held", live, "active", len(s.npcs.active))
    print("errors", errors.counts())
    app.unload()
    shutil.rmtree(data, ignore_errors=True)


if __name__ == "__main__":
    main()
