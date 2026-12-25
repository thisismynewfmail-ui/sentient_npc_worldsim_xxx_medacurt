"""Who is behind a wall is neither drawn nor posed as often as who can be seen (web/js/behind.js) - and nobody ever notices.

In a real browser, with the game's own people in a town of twenty-five houses with doors and windows: a camera walks through it, runs through it, looks about,
goes in and out, people walk in and out of their doors; every single picture is held against the same picture with everybody in it, and may not differ from it
in one pixel - with the graphics card's answers as late as they get. Then a house falls down before one's eyes.

    python tests/test_behind.py [frames]          (about a minute; needs Node.js and Playwright, skipped without)
"""
import json
import os
import random
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


def main():
    node = shutil.which("node")
    if not node or subprocess.run([node, "-e", "require.resolve('playwright')"], cwd=ROOT, capture_output=True).returncode:
        print("(Node.js or Playwright not installed: skipped)")
        return 0
    from sentient.life import culture as K
    from sentient.life import npc as N
    rng = random.Random(5)
    people = [N.NPC(N.make_npc(rng, "b%d" % i, None, None, sex="mf"[i % 2], culture=list(K.PEOPLES)[i % len(K.PEOPLES)], age=float(rng.choice([8, 19, 27, 34, 45, 63])), wealth_tier=i % 5)).appearance() for i in range(44)]
    tmp = tempfile.mkdtemp(prefix="behind_")
    with open(os.path.join(tmp, "people.json"), "w") as f:
        json.dump({"people": people}, f)
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    srv = subprocess.Popen([sys.executable, "main.py", "--no-browser", "--port", str(port), "--data", tmp], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen("http://127.0.0.1:%d/api/state" % port, timeout=2).read()
                break
            except OSError:
                time.sleep(0.25)
        return subprocess.run([node, os.path.join("tests", "behind_browser.mjs"), "http://127.0.0.1:%d" % port, os.path.join(tmp, "people.json")] + sys.argv[1:2], cwd=ROOT, timeout=240).returncode
    finally:
        srv.terminate()
        srv.wait(10)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
