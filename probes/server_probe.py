"""Real server (main.py) with test_hud's world options; a WebSocket client joins, toggles creative, and times the answer.
Also samples the game thread's stack (py-spy-free: faulthandler via SIGUSR1 is not portable, so we time message gaps)."""
import json, os, socket, subprocess, sys, tempfile, time, urllib.request, shutil, queue
ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "tests"))
from wsclient import WSClient


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def api(port, path, body=None):
    req = urllib.request.Request("http://127.0.0.1:%d/api/%s" % (port, path),
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Content-Type": "application/json"}, method="POST" if body is not None else "GET")
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode())


if __name__ == "__main__":
    data = tempfile.mkdtemp(prefix="srvprobe_")
    port = free_port()
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    log = open(os.path.join(data, "server.log"), "w")
    srv = subprocess.Popen([sys.executable, "-B", "main.py", "--no-browser", "--port", str(port), "--data", data],
                           cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, env=env)
    try:
        for _ in range(150):
            try:
                api(port, "state"); break
            except Exception:
                time.sleep(0.2)
        api(port, "new", {"name": "Hud", "seed": "4242", "size": 2048, "party": True, "start": "town", "player_name": "Tester"})
        t0 = time.time()
        while True:
            st = api(port, "state")
            if st.get("job", {}).get("error"):
                print("world error", st["job"]["error"]); sys.exit(1)
            if st.get("job", {}).get("done") and st.get("session"):
                break
            time.sleep(0.5)
        print("world ready in %.1f s" % (time.time() - t0))
        ws = WSClient("127.0.0.1", port)
        ws.send({"t": "join"})
        got = {}
        t1 = time.time()
        last = time.time(); gaps = []
        while time.time() - t1 < 25:
            try:
                m = ws.q.get(timeout=1.0)
            except queue.Empty:
                gaps.append(round(time.time() - last, 1)); continue
            now = time.time(); gaps.append(round(now - last, 2)); last = now
            got[m.get("t")] = got.get(m.get("t"), 0) + 1
        print("messages in 25 s after join:", dict(sorted(got.items(), key=lambda kv: -kv[1])[:14]))
        print("largest gaps between messages (s):", sorted(gaps)[-6:])
        ws.send({"t": "creative", "on": True})
        t2 = time.time(); ok = None
        while time.time() - t2 < 40:
            try:
                m = ws.q.get(timeout=1.0)
            except queue.Empty:
                continue
            if m.get("t") == "hud" and (m.get("hud") or {}).get("creative"):
                ok = time.time() - t2; break
        print("creative acknowledged by hud after:", ("%.2f s" % ok) if ok is not None else "NEVER (40 s)")
    finally:
        srv.terminate()
        try:
            srv.wait(10)
        except Exception:
            srv.kill()
        log.close()
        tail = open(os.path.join(data, "server.log")).read()[-2500:]
        print("--- server log tail ---\n" + tail)
        shutil.rmtree(data, ignore_errors=True)
