"""Time the game loop (Session._tick) near the player, with whatever hives the world grows, and profile it."""
import io, os, sys, time, tempfile, shutil, cProfile, pstats
ROOT = sys.argv[1]
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 4242
sys.path.insert(0, ROOT)
from sentient.app import App


class FakeWS:
    def __init__(self): self.out = []
    def send_json(self, m): self.out.append(m)
    def send_text(self, t): pass
    def send_binary(self, b): pass


if __name__ == "__main__":
    data = tempfile.mkdtemp(prefix="tickprobe_")
    app = App(ROOT, data); app.settings["llm"]["enabled"] = False
    app.new_world({"name": "P", "seed": SEED, "size": 2048})
    while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
    s = app.session; s.stop()
    ws = FakeWS(); conn = app.connect(ws)
    s._handle(conn, {"t": "join"})
    p = s.player
    cx, cz = int(p.pos[0]) >> 4, int(p.pos[2]) >> 4
    for dx in range(-3, 4):
        for dz in range(-3, 4): s.world.request(cx + dx, cz + dz)
    for dx in range(-3, 4):
        for dz in range(-3, 4): s.world.wait_chunk(cx + dx, cz + dz, 30)
    H = getattr(s, "hollow", None)
    print("hives:", len(H.hives) if H else None, "active npcs:", len(s.npcs.active))
    ts = []
    for i in range(400):
        t = time.perf_counter(); s._tick(0.05); ts.append(time.perf_counter() - t)
    ts.sort()
    print("tick ms: mean %.1f  p50 %.1f  p95 %.1f  max %.1f" % (1000 * sum(ts) / len(ts), 1000 * ts[len(ts) // 2],
                                                               1000 * ts[int(len(ts) * .95)], 1000 * ts[-1]))
    pr = cProfile.Profile(); pr.enable()
    for i in range(100): s._tick(0.05)
    pr.disable(); st = io.StringIO(); pstats.Stats(pr, stream=st).sort_stats("cumulative").print_stats(20)
    print(st.getvalue()[:4000])
    app.unload(); shutil.rmtree(data, ignore_errors=True)
