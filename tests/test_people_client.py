"""The people as they are drawn (web/js/folk/), in a real browser - but no world, no server but for the files.

    python tests/test_people_client.py          (about half a minute; Node and Playwright)

  * every gene of the figure and of the face moves the measure it is named for, one way, in every form, by enough to be seen;
  * people of every people and every age can be made; so can every garment a people makes, on a slight body and a stout one, and every
    head of hair under every kind of hat - quickly, and with room for it all on the sheet it is painted on;
  * whoever has nothing on is still in their smallclothes, whatever their age;
  * a hat taken off, the hair is there; an adult can be looked at layer by layer, a child's clothes stay on; a skin file is taken apart
    into what it shows, and comes off in layers;
  * a shot at the eye that is seen is a shot in the eye (life/anatomy.py), wherever the genes put it; on hands and knees they fit under
    one block.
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
sys.path.insert(0, os.path.join(ROOT, "tests"))


def skins():
    """Drawn here: narrow arms with hair and a second sheet; broad arms, a hat on a bare head; the old half sheet; and one that is none."""
    import base64
    import struct
    import zlib
    ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))             # noqa: E731

    def png(px, w, h):
        raw = b"".join(b"\0" + b"".join(bytes(px[y * 64 + x]) for x in range(w)) for y in range(h))
        return "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")).decode()

    def faces(o, w, h, d):
        u, v = o
        return {"top": (u + d, v, w, d), "bottom": (u + d + w, v, w, d), "right": (u, v + d, d, h), "front": (u + d, v + d, w, h), "left": (u + d + w, v + d, d, h), "back": (u + 2 * d + w, v + d, w, h)}

    def make(slim, skin, hair, eye, shirt, pants, shoe, over, hat=None):
        P = [(0, 0, 0, 0)] * 4096

        def put(o, w, h, d, fn):
            for n, (X, Y, W, H) in faces(o, w, h, d).items():
                for y in range(H):
                    for x in range(W):
                        c = fn(n, x, y)
                        if c:
                            P[(Y + y) * 64 + X + x] = tuple(c) + (255,)
        aw = 3 if slim else 4

        def head(n, x, y):
            if n == "front":
                return hair if (y < 2 and not hat) else (250, 250, 252) if y == 4 and x in (1, 6) else eye if y == 4 and x in (2, 5) else skin
            return skin if hat or n == "bottom" else hair
        put((0, 0), 8, 8, 8, head)
        put((16, 16), 8, 12, 4, lambda n, x, y: pants if y >= 10 else shirt)
        for o in ((40, 16), (32, 48)):
            put(o, aw, 12, 4, lambda n, x, y: skin if y >= 9 or n == "bottom" else shirt)
        for o in ((0, 16), (16, 48)):
            put(o, 4, 12, 4, lambda n, x, y: shoe if y >= 10 or n == "bottom" else pants)
        put((32, 0), 8, 8, 8, (lambda n, x, y: hat if n == "top" or y < 3 else None) if hat else (lambda n, x, y: hair if n in ("top", "back") else None))
        put((16, 32), 8, 12, 4, lambda n, x, y: over if y < 8 else None)
        for o in ((40, 32), (48, 48)):
            put(o, aw, 12, 4, lambda n, x, y: over if y < 6 else None)
        for o in ((0, 32), (0, 48)):
            put(o, 4, 12, 4, lambda n, x, y: pants if 3 < y < 6 else None)
        return P
    A = make(True, (246, 212, 184), (206, 120, 60), (84, 150, 90), (120, 170, 120), (110, 76, 52), (90, 92, 100), (60, 92, 60))
    B = make(False, (196, 146, 108), (40, 30, 26), (70, 110, 180), (176, 60, 56), (52, 62, 92), (40, 34, 32), (58, 58, 66), hat=(210, 180, 90))
    return [png(A, 64, 64), png(B, 64, 64), png(B, 64, 32), png([(9, 9, 9, 255)] * 4096, 64, 48)]


def main():
    node = shutil.which("node")
    if not node:
        print("(Node.js not installed: skipped)")
        return 0
    from sentient.items import clothing as C
    from sentient.life import culture as K
    from sentient.life import npc as N
    rng = random.Random(11)
    people = []
    for c in K.PEOPLES:
        for i, (sex, age) in enumerate((("f", 24), ("m", 31), ("f", 9), ("m", 14), ("f", 71), ("m", 2), ("f", 17), ("m", 66))):
            people.append(N.NPC(N.make_npc(rng, "c%s%d" % (c, i), None, None, sex=sex, culture=c, age=float(age), wealth_tier=i % 5)).appearance())
    plain = {"outer_top": C.garment("tunic", rng, 1), "outer_bottom": C.garment("breeches", rng, 1), "feet_outer": C.garment("ankle_boots" if "ankle_boots" in C.CLOTHES else "sneakers", rng, 1)}
    garments = [{"key": k, "folk": t["folk"], "g": t["g"], "inst": C.garment(k, rng, 1), "with": plain} for k, t in C.FOLK.items()]
    tmp = tempfile.mkdtemp(prefix="people_client_")
    with open(os.path.join(tmp, "people.json"), "w") as f:
        json.dump({"people": people, "garments": garments, "skins": skins()}, f)
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    srv = subprocess.Popen([sys.executable, "main.py", "--no-browser", "--port", str(port), "--data", tmp], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(120):
            try:
                urllib.request.urlopen("http://127.0.0.1:%d/api/state" % port, timeout=2).read()
                break
            except OSError:
                time.sleep(0.25)
        return subprocess.run([node, os.path.join("tests", "people_client.mjs"), "http://127.0.0.1:%d" % port, os.path.join(tmp, "people.json")], cwd=ROOT, timeout=240).returncode
    finally:
        srv.terminate()
        srv.wait(10)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
