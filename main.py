"""Sentient World: Rust & Bloom - entry point.

Starts the local simulation server (HTTP + WebSocket on 127.0.0.1) and opens
the game in your browser.  Everything runs on this machine; the only outbound
connection the game ever makes is to the LLM endpoint configured in Settings.
Nobody else can reach it - unless it is started with --listen, which shares it
with the local network, on the same port.

    python main.py                 # start and open the browser
    python main.py --port 8765     # choose the port (the next free one is used if taken)
    python main.py --no-browser    # just run the server
    python main.py --listen        # share it on the local network: other devices open the address it prints
    python main.py --data DIR      # where saves/settings live (default: ./userdata next to the program)
"""
import argparse
import multiprocessing
import os
import sys
import threading
import time
import webbrowser


def app_root():
    """Folder that contains the 'web' directory (works from source, PyInstaller and the bundled launcher)."""
    if getattr(sys, "frozen", False):
        base = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
        if os.path.isdir(os.path.join(base, "web")):
            return base
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def default_data_dir(root):
    env = os.environ.get("SENTIENT_DATA")
    if env:
        return env
    if getattr(sys, "frozen", False) or os.environ.get("SENTIENT_EXE_DIR"):
        base = os.environ.get("SENTIENT_EXE_DIR") or os.path.dirname(sys.executable)
        return os.path.join(base, "SentientWorldData")
    return os.path.join(root, "userdata")


def lan_addresses():
    """This machine's own addresses on the local network, the one it would use first."""
    import socket
    found = []
    # (a datagram socket "connected" to a far address sends nothing: it only tells which of our own it would go out by)
    for far in ("192.168.255.254", "10.255.255.254", "172.31.255.254", "198.51.100.1"):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            try:
                s.connect((far, 9))
                found.append(s.getsockname()[0])
            except OSError:
                pass
    try:
        found += socket.gethostbyname_ex(socket.gethostname())[2]
    except OSError:
        pass
    out = []
    for ip in found:
        if ip not in out and not ip.startswith(("127.", "0.")):
            out.append(ip)
    # (169.254: what a machine calls itself when no network answers - of use only where there is nothing better)
    return [ip for ip in out if not ip.startswith("169.254.")] or out


def main(argv=None):
    ap = argparse.ArgumentParser(description="Sentient World: Rust & Bloom")
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--host", default="127.0.0.1", help="the address to serve on (default: this machine only)")
    ap.add_argument("--listen", nargs="?", const="0.0.0.0", default=None, metavar="ADDRESS",
                    help="share the game on the local network, on the same port (every address of this machine, or the one given)")
    ap.add_argument("--no-browser", action="store_true")
    ap.add_argument("--data", default=None)
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args(argv)
    host = args.listen or args.host
    root = app_root()
    sys.path.insert(0, root)
    from sentient import GAME_TITLE, VERSION
    from sentient.app import App
    from sentient.net.server import serve
    data = args.data or default_data_dir(root)
    os.makedirs(data, exist_ok=True)
    app = App(root, data)
    srv, th, port = serve(app, os.path.join(root, "web"), host, args.port, args.verbose)
    everywhere = host in ("0.0.0.0", "")
    url = "http://%s:%d/" % ("127.0.0.1" if everywhere else host, port)
    if everywhere:
        app.lan = ["http://%s:%d/" % (ip, port) for ip in lan_addresses()]
    elif not host.startswith("127.") and host != "localhost":
        app.lan = [url]
    print("=" * 64)
    print(" %s  v%s" % (GAME_TITLE, VERSION))
    print(" Running at %s" % url)
    if app.lan:
        print(" On your network: %s" % "  or  ".join(app.lan))
        print("   (open it on any device on the same network; one browser plays at a time, the others watch -")
        print("   if it can't be reached, let Python through this machine's firewall for private networks)")
    elif everywhere:
        print(" On your network: no network found - connect this machine to one and start again")
    print(" Saves and settings: %s" % data)
    print(" Close this window (or press Ctrl+C) to quit. The world is saved automatically.")
    print("=" * 64)
    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    # closing the console window (Windows: SIGBREAK) or a terminate request: save, then stop. The handler only raises a
    # plain flag: setting the Event inside a signal handler could deadlock when a second signal arrives while the first
    # is still inside Event.set() (it holds the Event's lock), leaving the server running and its port taken
    import signal
    asked = []

    def _on_signal(*_):
        asked.append(1)

    for sig_name in ("SIGBREAK", "SIGTERM"):
        sig = getattr(signal, sig_name, None)
        if sig is not None:
            try:
                signal.signal(sig, _on_signal)
            except (ValueError, OSError):
                pass
    try:
        while not app.shutdown_event.is_set() and not asked:
            time.sleep(0.25)
        app.shutdown_event.set()              # (from here, not from the handler: anyone waiting on it hears)
        print("Goodbye.")
    except KeyboardInterrupt:
        print("Saving and shutting down...")
    finally:
        try:
            app.unload()
            from sentient.persist import writer
            writer.flush()                    # every save is on disk before the process ends
        except Exception as e:
            print("save on exit failed:", e)
        try:
            srv.shutdown()
        except Exception:
            pass
    # Everything is saved and on disk.  Leave at once: a normal interpreter exit waits for the worker pools'
    # threads and processes, and one busy or stuck worker could keep the game window open (frozen) forever.
    sys.stdout.flush()
    sys.stderr.flush()
    os._exit(0)


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
