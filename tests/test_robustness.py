"""The game loop's safety nets: errors, a person whose update keeps failing, and the browser's questions about looks.

  * an error caught in the game loop is printed in full once, then only counted - one line with the count at most
    every REPEAT_EVERY seconds (and on flush), however often it fires and for however many people; each new error is
    printed in full; every one goes to <data>/errors.log, which is started afresh past LOG_MAX; report() outside an
    exception does nothing;
  * in a real world, a person whose update raises tick after tick lets go of what they were doing after three in a row
    (the next decision starts afresh) and goes on living; everyone else is updated all the while; the error is printed
    once and counted;
  * the browser's request for people's looks is always answered: a look for each person in the world, null for anyone
    who is not (gone to the background, never there, not even an id) - so the browser never waits for an answer that
    never comes (people met after a long walk stayed invisible) - and at most 40 at a time;
  * a browser that drops a connection - mid-answer (a reload, a closed tab, a chunk fetch it gave up on), mid-request,
    or idle between two requests - is normal: nothing is printed, counted or logged for it, whatever the OS calls it
    (Windows: ConnectionAbortedError, WinError 10053, or ConnectionResetError, 10054; Linux: BrokenPipeError or
    ConnectionResetError), the connection is let go and the server answers the next browser in full; any other error
    in a request is still printed.

    python tests/test_robustness.py [seed]
"""
import io
import json
import os
import shutil
import sys
import tempfile
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


# ====================================================================================================== 1. errors
def t_errors():
    from sentient.core import errors
    tmp = tempfile.mkdtemp(prefix="errors_")
    clock = [1000.0]
    real_time = errors.time
    errors.time = types.SimpleNamespace(time=lambda: clock[0], strftime=time.strftime)
    log_max = errors.LOG_MAX
    try:
        errors.reset()
        errors.set_log_dir(tmp)
        out = io.StringIO()

        def broken(k):
            return {"a": 1}["b%d" % (k % 1)]          # the same KeyError, from the same line, every time

        def other():
            return 1 / 0

        def fire(fn, who, *a):
            try:
                fn(*a)
            except Exception:
                return errors.report("npc update", who=who, out=out)
            return None

        firsts = [fire(broken, "n%d" % (k % 5), k) for k in range(100)]
        text = out.getvalue()
        check(firsts[0] is True and not any(firsts[1:]) and text.count("Traceback") == 1 and "(n0)" in text,
              "an error is printed in full once (%d tracebacks for 100 times) and named with who it happened to"
              % text.count("Traceback"))
        check("happened" not in text, "... and its repeats are only counted, nothing printed within %d s" % errors.REPEAT_EVERY)
        clock[0] += errors.REPEAT_EVERY + 1
        fire(broken, "n1", 0)
        line = [ln for ln in out.getvalue().splitlines() if "happened" in ln]
        check(len(line) == 1 and "100 more times" in line[0] and "101 in all" in line[0] and "5 people" in line[0]
              and "KeyError" in line[0],
              "after %d s one line counts the repeats: %s" % (errors.REPEAT_EVERY, line[0] if line else None))
        n0 = len(out.getvalue())
        first_other = fire(other, None)
        check(first_other is True and out.getvalue()[n0:].count("Traceback") == 1 and "ZeroDivisionError" in out.getvalue()[n0:],
              "a different error is printed in full too")
        for k in range(7):
            fire(broken, "n2", k)
        n1 = len(out.getvalue())
        errors.flush(out)
        flushed = out.getvalue()[n1:]
        check("7 more times" in flushed and "ZeroDivision" not in flushed,
              "flush (on save and at shutdown) prints the repeats waiting to be told, and nothing for an error with none")
        c = errors.counts()
        key = next((k for k in c if k.startswith("KeyError at test_robustness.py")), None)
        check(key is not None and c[key] == 108 and any(k.startswith("ZeroDivisionError") for k in c),
              "counts() totals each error by where it happened (%s)" % c)
        with open(os.path.join(tmp, "errors.log"), encoding="utf-8") as f:
            log = f.read()
        check(log.count("Traceback") == 2 and "101 in all" in log and "in npc update (n0)" in log,
              "errors.log holds each error in full once and the repeat lines")
        check(errors.report("nothing") is False, "report() with no exception being handled does nothing")
        errors.LOG_MAX = 300
        errors.reset()
        fire(broken, "n9", 0)
        fire(other, "n9")
        check(os.path.exists(os.path.join(tmp, "errors.log.1")),
              "errors.log is started afresh past its size limit (the old one kept as errors.log.1)")
    finally:
        errors.LOG_MAX = log_max
        errors.time = real_time
        errors.set_log_dir(None)
        errors.reset()
        shutil.rmtree(tmp, ignore_errors=True)


# ====================================================================================================== 2. in a world
def t_world(seed):
    from sentient.app import App
    from sentient.ai import actions as A
    from sentient.core import errors
    from test_captivity import join

    data = tempfile.mkdtemp(prefix="robust_")
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Robust", "seed": seed, "size": 2048})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        check(not app.job.get("error"), "a world is made (%s)" % app.job.get("error"))
        s, conn, ws = join(app)
        for _ in range(60):
            s._tick(0.05)
        mgr = s.npcs
        # (people: an android on a hook or a shelf has nothing it could be getting on with)
        people = [n for n in mgr.active.values() if n.alive and mgr.brains.get(n.id) and not n.d.get("android") and not n.d.get("species")]
        check(len(people) >= 3, "people about the player (%d)" % len(people))
        if len(people) < 3:
            return

        # ---- someone whose update keeps raising - here because the way they were going is broken, outside the
        # action's own step (which the brain already catches)
        class BrokenWay(A.Action):
            name = "broken_way"
            label = "going somewhere"
            group = "idle"
            interruptible = False

            @property
            def mover(self):
                raise RuntimeError("a broken way")

            @mover.setter
            def mover(self, v):
                pass

            def start(self, npc, ctx):
                return True

            def step(self, npc, ctx, dt):
                return "run"

        n = people[0]
        others = people[1:]
        br = mgr.brains[n.id]
        if br.current is not None:
            br.finish(mgr, interrupted=True)
        br.current = BrokenWay()
        br.interrupt = None
        n.next_think = mgr.now() + 1e6                 # (nothing else to decide meanwhile: the broken way stays theirs)
        errors.reset()
        err = io.StringIO()
        real_err = sys.stderr
        sys.stderr = err
        before = {o.id: (list(o.pos), getattr(o, "next_think", 0.0)) for o in others}
        try:
            states = []
            for k in range(4):
                s._tick(0.05)
                states.append((br.current is not None and br.current.name, mgr._failing.get(n.id)))
        finally:
            sys.stderr = real_err
        text = err.getvalue()
        check(states[0][0] == "broken_way" and states[1][0] == "broken_way" and states[2][0] is False,
              "after three failing updates in a row they let go of what they were doing (%s)" % states)
        check(n.debug.get("recovered", "").startswith("dropped broken_way"), "... and say so in their debug view (%r)"
              % n.debug.get("recovered"))
        check(text.count("Traceback") == 1 and "RuntimeError: a broken way" in text and "(%s)" % n.id in text,
              "the error is printed once, with who it happened to (%d tracebacks)" % text.count("Traceback"))
        c = errors.counts()
        check(any(k.startswith("RuntimeError") and v == 3 for k, v in c.items()), "... and counted (%s)" % c)
        n.next_think = 0.0
        for _ in range(40):
            s._tick(0.05)
        check(n.id not in mgr._failing and n.alive and n.id in mgr.active,
              "they go on living: no more failures, a decision of their own (%s)" % (br.current.name if br.current else None))
        moved = sum(1 for o in others if o.alive and (list(o.pos) != before[o.id][0] or getattr(o, "next_think", 0.0) != before[o.id][1]))
        check(moved >= 1, "everyone else was updated all the while (%d of %d moved or thought)" % (moved, len(others)))

        # ---- the browser's request for looks: answered for everyone asked about
        gone = None
        for nid, sm in mgr.index.items():
            if nid not in mgr.active:
                gone = nid
                break
        ask = [others[0].id, others[1].id if len(others) > 1 else others[0].id, "n_nobody", 12] + ([gone] if gone else [])
        ws.out.clear()
        s._handle(conn, {"t": "npc_app", "ids": ask})
        ans = [m for m in ws.out if m.get("t") == "npc_app"]
        apps = json.loads(json.dumps(ans[-1]["apps"])) if ans else {}
        check(bool(ans) and isinstance(apps.get(others[0].id), dict) and apps[others[0].id],
              "the look of someone in the world is sent")
        check("n_nobody" in apps and apps["n_nobody"] is None and "12" in apps and apps["12"] is None
              and (gone is None or (gone in apps and apps[gone] is None)),
              "anyone not in the world is answered too, with null (never there, not an id, gone to the background: %s)" % gone)
        ws.out.clear()
        s._handle(conn, {"t": "npc_app", "ids": ["x%d" % k for k in range(60)]})
        ans = [m for m in ws.out if m.get("t") == "npc_app"]
        check(bool(ans) and len(ans[-1]["apps"]) == 40, "at most 40 at a time (%d)" % (len(ans[-1]["apps"]) if ans else 0))
    finally:
        if app is not None:
            try:
                app.unload()
            except Exception:
                pass
        shutil.rmtree(data, ignore_errors=True)


# ====================================================================================================== 3. a browser that goes away
def t_http():
    """The browser drops a connection while the server is still answering it, or between two requests on it: a reload,
    a closed tab, a chunk fetch it gave up on.  That is normal and never an error - Windows calls it
    ConnectionAbortedError (WinError 10053) or ConnectionResetError (10054), Linux BrokenPipeError or
    ConnectionResetError - so nothing is printed, counted or logged for it.  Any other error still is."""
    import http.client
    import socket
    import struct
    import threading
    from sentient.core import errors
    from sentient.net import server as SRV
    web = os.path.join(ROOT, "web")
    drops = (ConnectionAbortedError(10053, "An established connection was aborted by the software in your host machine"),
             ConnectionResetError(10054, "An existing connection was forcibly closed by the remote host"),
             BrokenPipeError(32, "Broken pipe"))
    real_err = sys.stderr
    caught = io.StringIO()
    errors.reset()
    sys.stderr = caught                             # (where socketserver and errors.report print)
    srv = None
    started = False
    try:
        # the handler, answering a browser that has gone: a script it was sending, a request body it was reading
        class Gone:
            def __init__(self, exc):
                self.exc = exc

            def write(self, b):
                raise self.exc

            def read(self, n=-1):
                raise self.exc

            def flush(self):
                raise self.exc

        app = types.SimpleNamespace(http_post=lambda path, body: (200, {}, "json"))
        fake = types.SimpleNamespace(app=app, web_root=web, verbose=False)
        quiet = []
        for exc in drops:
            for method, path, headers in (("GET", "/js/skin.js", {"Accept-Encoding": "gzip"}),
                                          ("POST", "/api/settings", {"Content-Length": "40"})):
                h = SRV.Handler.__new__(SRV.Handler)
                h.server, h.path, h.command, h.headers = fake, path, method, headers
                h.request_version, h.requestline = "HTTP/1.1", "%s %s HTTP/1.1" % (method, path)
                h.client_address, h.close_connection = ("127.0.0.1", 49327), False
                h.wfile = h.rfile = Gone(exc)
                n0 = len(caught.getvalue())
                (h.do_GET if method == "GET" else h.do_POST)()
                quiet.append((method, type(exc).__name__, caught.getvalue()[n0:] == "" and not errors.counts()
                              and h.close_connection))
        check(all(q[2] for q in quiet), "a browser gone in the middle of a script (/js/skin.js) or of a request it sent: "
              "nothing printed or counted, and the connection is let go (%s)" % [q[:2] for q in quiet if not q[2]])

        # the server: a connection dropped between requests (the keep-alive read) - and any other error, still told
        srv = SRV.Server(("127.0.0.1", 0), app, web)

        def told(exc):
            n0 = len(caught.getvalue())
            try:
                raise exc
            except Exception:
                srv.handle_error(None, ("127.0.0.1", 49328))
            return caught.getvalue()[n0:]
        outs = [told(exc) for exc in drops]
        check(all(o == "" for o in outs), "a connection the browser dropped between requests is not printed (%s)"
              % [type(e).__name__ for e, o in zip(drops, outs) if o])
        o = told(ValueError("a real bug"))
        check("Traceback" in o and "ValueError: a real bug" in o, "... while any other error in a request is still printed in full")

        # the real thing: a server on a free port, and browsers that reset their connections mid-answer, mid-request
        # and while idle between requests - then one that reads its script to the end
        th = threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        th.start()
        started = True
        port = srv.server_address[1]
        big = max((os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(web, "js")) for f in fs if f.endswith(".js")),
                  key=os.path.getsize)
        big = "/" + os.path.relpath(big, web).replace(os.sep, "/")
        n0 = len(caught.getvalue())
        for k in range(12):
            c = socket.create_connection(("127.0.0.1", port), timeout=5)
            c.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))   # close = a reset, as a browser that gives up
            if k % 3 != 2:
                c.sendall(("GET %s HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n" % big).encode())   # (no gzip: the whole file)
                if k % 3 == 1:
                    c.recv(64)                      # the answer has begun
            c.close()
        time.sleep(1.0)
        hc = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
        hc.request("GET", "/js/skin.js")
        r = hc.getresponse()
        body = r.read()
        hc.close()
        time.sleep(0.2)
        live = caught.getvalue()[n0:]
        check(live == "" and not errors.counts(), "12 browsers that reset their connection (mid-answer of %s, mid-request, "
              "idle): nothing printed or counted (%r)" % (big, live[:300]))
        check(r.status == 200 and len(body) > 1000, "... and the server answers the next one in full (%d, %d bytes)"
              % (r.status, len(body)))
    finally:
        sys.stderr = real_err
        if srv is not None:
            if started:
                srv.shutdown()
            srv.server_close()
        errors.reset()


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 777
    t0 = time.time()
    t_errors()
    t_http()
    t_world(seed)
    print(("\n%d FAILED" % len(FAILS) if FAILS else "\nALL OK") + " in %.0fs" % (time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
