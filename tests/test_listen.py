"""Sharing the game on the local network (main.py --listen), and what goes with more than one browser: a real server, real connections.

    python tests/test_listen.py

  * without --listen nobody but this machine reaches it, as ever; with it the same port answers on this machine's address on the network
    as well, and the console and the start menu say which address that is;
  * a guest - a browser on another machine; not one here that uses this machine's own address - plays and sets things, but does not read the
    language model's key, send it somewhere else or wipe it out, and Quit in a guest's menu saves the world and leaves the server running;
  * there is one player, however many browsers: the last one to come in has the controls, the others are told so, what they say of where you
    are counts for nothing, and they see what the one at the controls sees; to come in again is to take over; a line that drops and comes
    back goes on looking on; whoever is left when the one at the controls goes, has them - so too when a guest quits while others have the
    world open: it goes on for them;
  * a save asked for while the game goes on (the pause menu's) answers at once and says when it is done, on the disk by then;
  * a world closed by one browser: the others are told.

(The page's side of it - the plate "Looking on", its keys, the eyes that follow - is in tests/test_hud.py.)  Skipped where this machine is on no
network but for the parts that need none.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from http.client import HTTPConnection

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, ROOT)
from wsclient import WSClient  # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return bool(ok)


def http(host, port, path, body=None, timeout=60, source=None):
    """source: the address it comes from - this machine's own on the network, to one that is not that: to the server that is a guest."""
    c = HTTPConnection(host, port, timeout=timeout, source_address=(source, 0) if source else None)
    try:
        c.request("GET" if body is None else "POST", path, body=None if body is None else json.dumps(body), headers={"Content-Type": "application/json"})
        r = c.getresponse()
        d = r.read()
        return json.loads(d) if (r.getheader("Content-Type") or "").startswith("application/json") else d
    finally:
        c.close()


def reaches(host, port):
    try:
        with socket.create_connection((host, port), timeout=3):
            return True
    except OSError:
        return False


class Server:
    """The game as somebody starts it."""

    def __init__(self, data, port, *args):
        self.log = os.path.join(data, "console.txt")
        self.port = port
        self.f = open(self.log, "w", encoding="utf-8")
        self.p = subprocess.Popen([sys.executable, "-u", os.path.join(ROOT, "main.py"), "--no-browser", "--port", str(port), "--data", data] + list(args), stdout=self.f, stderr=subprocess.STDOUT)
        for _ in range(160):
            try:
                self.state = http("127.0.0.1", port, "/api/state", timeout=3)
                return
            except Exception:
                time.sleep(0.25)
        self.p.kill()                                                         # (nothing is left running behind a test that fails)
        self.p.wait()
        self.f.close()
        raise RuntimeError("the server does not start: " + self.says())

    def says(self):
        with open(self.log, encoding="utf-8", errors="replace") as f:
            return f.read()

    def stop(self):
        if self.p.poll() is None:
            try:
                http("127.0.0.1", self.port, "/api/shutdown", {})
                self.p.wait(timeout=60)
            except Exception:
                self.p.kill()
        self.f.close()


def at(ws, timeout=3.0):
    """The last of the eyes' messages that has come by now."""
    time.sleep(timeout)
    return [m for m in ws.drain() if m.get("t") == "eyes"]


def main():
    t0 = time.time()
    import main as M
    lan = M.lan_addresses()
    print("     this machine on the network: %s" % (lan or "nowhere"))
    data = tempfile.mkdtemp(prefix="listen_")
    port = 8900 + os.getpid() % 90
    srv = None
    try:
        # ---- alone, as ever
        srv = Server(data, port)
        check("On your network" not in srv.says() and srv.state.get("lan") == [], "without --listen no address is given out")
        if lan:
            check(not reaches(lan[0], port), "... and nobody else reaches it (%s:%d)" % (lan[0], port))
        srv.stop()
        # ---- shared
        srv = Server(data, port, "--listen")
        check(("Running at http://127.0.0.1:%d/" % port) in srv.says(), "with --listen it runs on the same port, open here as before")
        if lan:
            url = "http://%s:%d/" % (lan[0], port)
            check(url in srv.says() and url in srv.state["lan"], "the console and the start menu say where the others find it (%s)" % url)
        guest = lan[0] if lan else None
        if lan:
            page = http(lan[0], port, "/")
            check(b"<html" in page.lower() and not http(lan[0], port, "/api/state").get("guest"), "the page opens there; opened here by that address one is no guest")
            check(http("127.0.0.1", port, "/api/state", source=guest).get("guest") is True and not srv.state.get("guest"), "a browser on another machine knows that it is one")
            # what is not theirs
            http("127.0.0.1", port, "/api/settings", {"llm": {"api_key": "sk-secret", "endpoint": "http://127.0.0.1:9/v1", "enabled": False}})
            sees = http("127.0.0.1", port, "/api/settings", source=guest)
            check("sk-secret" not in json.dumps(sees) and sees["llm"]["api_key"], "a guest does not read the language model's key (%r)" % sees["llm"]["api_key"])
            after = http("127.0.0.1", port, "/api/settings", {"llm": {"api_key": "x", "endpoint": "http://elsewhere.example/v1", "timeout": 31}, "gameplay": {"subtitles": False}}, source=guest)
            mine = http("127.0.0.1", port, "/api/settings")
            check("sk-secret" not in json.dumps(after) and mine["llm"]["api_key"] == "sk-secret" and mine["llm"]["endpoint"] == "http://127.0.0.1:9/v1",
                  "... nor sends it anywhere else (%s)" % mine["llm"]["endpoint"])
            check(mine["llm"]["timeout"] == 31 and mine["gameplay"]["subtitles"] is False, "whatever else there is to set, a guest sets")
            after = http("127.0.0.1", port, "/api/settings/reset", {}, source=guest)
            mine = http("127.0.0.1", port, "/api/settings")
            check("sk-secret" not in json.dumps(after) and mine["llm"]["api_key"] == "sk-secret" and mine["llm"]["endpoint"] == "http://127.0.0.1:9/v1" and mine["gameplay"]["subtitles"] is True,
                  "... and sets back to what it was, but for the key")
            http("127.0.0.1", port, "/api/settings", {"llm": {"enabled": False}})
        # ---- a world
        check(http("127.0.0.1", port, "/api/new", {"name": "Shared", "seed": 11, "size": 2048, "party": False})["ok"], "a new world")
        while True:
            st = http("127.0.0.1", port, "/api/state")
            job = st.get("job") or {}
            if job.get("done") or job.get("error") or time.time() - t0 > 400:
                break
            time.sleep(0.5)
        if not check(st.get("session") and not job.get("error"), "it is made (%s)" % (job.get("error") or "%.0f s" % (time.time() - t0))):
            return 1
        http("127.0.0.1", port, "/api/settings", {"gameplay": {"autosave_minutes": 0}})
        A = WSClient("127.0.0.1", port)
        A.send({"t": "join"})
        w = A.wait(lambda m: m.get("t") == "welcome", 30)
        p = w["player"]["pos"]
        time.sleep(1.0)
        check(not any(m.get("t") in ("wheel", "eyes") for m in A.drain()), "one browser alone hears nothing of controls")
        B = WSClient("127.0.0.1", port, source=guest)
        B.send({"t": "join"})
        B.wait(lambda m: m.get("t") == "welcome", 30)
        a, b = A.wait(lambda m: m.get("t") == "wheel"), B.wait(lambda m: m.get("t") == "wheel")
        check(a["on"] is False and b["on"] is True, "a second one comes in: it has the controls, and the first is told")
        A.drain()
        here = [p[0] + 1.5, p[1], p[2]]
        for _ in range(4):
            B.send({"t": "hotbar", "i": 3})
            B.send({"t": "input", "p": here, "yaw": 1.25, "pitch": -0.2, "ground": True})
            A.send({"t": "input", "p": p, "yaw": -2.0, "pitch": 0.0, "ground": True})
            A.send({"t": "hotbar", "i": 6})
            time.sleep(0.06)
        e = at(A, 0.6)
        check(e and abs(e[-1]["p"][0] - here[0]) < 0.01 and e[-1]["yaw"] == 1.25 and e[-1]["h"] == 3 and all(abs(q["yaw"] + 2.0) > 0.01 for q in e),
              "who looks on sees where the other one goes and what they hold, and neither drags them back nor changes it (%s)" % (e[-1] if e else "nothing"))
        B.send({"t": "creative", "on": True})
        B.send({"t": "creative_give", "k": "b:cobblestone", "n": 5})
        B.send({"t": "creative", "on": False})
        has = lambda m: m.get("t") == "inv" and any(it and it["k"] == "b:cobblestone" for it in m["inv"]["slots"])
        check(B.wait(has, 15) and A.wait(has, 15), "what comes into the pack there is on the bar here too")
        A.send({"t": "join"})
        a, b = A.wait(lambda m: m.get("t") == "wheel"), B.wait(lambda m: m.get("t") == "wheel")
        check(a["on"] is True and b["on"] is False and abs(a["p"][0] - here[0]) < 0.01, "to come in again is to take over, from where you stand (%s)" % a["p"])
        # a line that drops and comes back
        B.sock.close()
        B2 = WSClient("127.0.0.1", port, source=guest)
        B2.send({"t": "join", "watch": True})
        b = B2.wait(lambda m: m.get("t") == "wheel", 15)
        time.sleep(0.5)
        check(b["on"] is False and not any(m.get("t") == "wheel" and not m["on"] for m in A.drain()), "whoever looked on when their line dropped goes on looking on")
        A.sock.close()
        b = B2.wait(lambda m: m.get("t") == "wheel" and m["on"], 15)
        check(b.get("left") is True, "the one at the controls goes: they are with the one that is left")
        B2.sock.close()
        time.sleep(0.5)
        B2 = WSClient("127.0.0.1", port, source=guest)
        B2.send({"t": "join", "watch": True})
        b = B2.wait(lambda m: m.get("t") == "wheel", 15)
        check(b["on"] is True, "whoever looked on and comes back to find nobody at the controls has them, and is told")
        # ---- saved while it goes on
        path = os.path.join(data, "saves", os.listdir(os.path.join(data, "saves"))[0], "player.json")
        was = os.path.getmtime(path) if os.path.exists(path) else 0
        B2.drain()
        t = time.time()
        r = http("127.0.0.1", port, "/api/save", {"soft": True}, source=guest)
        quick = time.time() - t
        note = B2.wait(lambda m: m.get("t") == "notify" and "World saved" in m.get("text", ""), 30)
        took = time.time() - t
        for _ in range(40):
            if os.path.exists(path) and os.path.getmtime(path) > was:
                break
            time.sleep(0.05)
        check(r.get("ok") and quick < 0.5 and note and os.path.getmtime(path) > was, "a save asked for from the game answers at once (%.0f ms) and is on the disk when it says so (%.1f s)" % (quick * 1000, took))
        # ---- quitting from there, and closing the world here
        if lan:
            r = http("127.0.0.1", port, "/api/shutdown", {}, source=guest)
            time.sleep(1.2)
            check(r.get("left") and srv.p.poll() is None and http("127.0.0.1", port, "/api/state")["session"], "Quit in a guest's menu leaves the game running here")
            C = WSClient("127.0.0.1", port)
            C.send({"t": "join", "watch": True})
            C.wait(lambda m: m.get("t") == "wheel" and not m["on"], 15)
            r = http("127.0.0.1", port, "/api/quit", {}, source=guest)
            B2.sock.close()                                                   # (as the page does then)
            m = C.wait(lambda m: m.get("t") in ("unloaded", "wheel"), 15)
            check(r.get("left") and m["t"] == "wheel" and m["on"] and http("127.0.0.1", port, "/api/state")["session"], "a guest that plays quits: the world goes on for whoever looked on, who has the controls")
            B2 = C
        B2.drain()
        http("127.0.0.1", port, "/api/quit", {})
        check(B2.wait(lambda m: m.get("t") == "unloaded", 30) is not None, "the world is closed: the other browser is told")
        srv.stop()
        text = srv.says()
        bad = [ln for ln in text.splitlines() if "Traceback" in ln]
        log = os.path.join(data, "errors.log")
        check(srv.p.returncode == 0 and not bad and not (os.path.exists(log) and os.path.getsize(log)), "it closes cleanly, with no errors (%s)" % (bad[:2] or srv.p.returncode))
    finally:
        if srv is not None and srv.p.poll() is None:
            srv.p.kill()
        shutil.rmtree(data, ignore_errors=True)
    print("%d failure(s)  (%.0f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
