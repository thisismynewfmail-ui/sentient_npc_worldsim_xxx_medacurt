import os, sys, time, json, tempfile, shutil
ROOT = sys.argv[1]
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
from sentient.app import App
class FakeWS:
    def __init__(self): self.out = []
    def send_json(self, m): self.out.append(m)
    def send_text(self, t): pass
    def send_binary(self, b): pass
if __name__ == "__main__":
    data = tempfile.mkdtemp(prefix="crprobe_")
    app = App(ROOT, data); app.settings["llm"]["enabled"] = False
    app.new_world({"name": "P", "seed": 4242, "size": 2048})
    while not (app.job.get("done") or app.job.get("error")): time.sleep(0.2)
    s = app.session; s.stop()
    ws = FakeWS(); conn = app.connect(ws)
    s._handle(conn, {"t": "join"})
    for _ in range(20): s._tick(0.05)
    sent0 = len(ws.out)
    t0 = time.time()
    try:
        s._handle(conn, {"t": "creative", "on": True})
    except Exception as e:
        import traceback; traceback.print_exc()
    print("handle took %.3f s" % (time.time() - t0))
    for _ in range(10): s._tick(0.05)
    print("gamemode:", s.player.gamemode)
    kinds = [m.get("t") for m in ws.out[sent0:]]
    print("sent after creative:", kinds[:40])
    from sentient.core import errors
    print("error counts:", errors.counts())
    app.unload(); shutil.rmtree(data, ignore_errors=True)
