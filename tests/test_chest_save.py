"""What is put into a chest stays in it (sentient/sim/interact.py, world.py, towns.py).

    python tests/test_chest_save.py            (about a minute)

  * things moved into and out of containers - dragged, shift-clicked, dropped out of the window, stacks halved and joined -
    before and after the game has been saved, are there again after a reload: every container, every slot, nothing lost and
    nothing twice;
  * the same when the player only walks away and comes back (the chunk is put on disk and read again);
  * whatever changes a container without saying so is kept as well (World.save looks for itself);
  * what stands in a building the town is still working on stays there when the world is loaded again: only the work done since
    the chunk was saved is laid into it, and no crew clears a container away that has something of the player's in it;
  * a real restart: the program itself is started, a chest filled over the network as a browser does it, the program is told to
    stop, started again, and the chest opened.
"""
import base64
import json
import os
import shutil
import signal
import socket
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
from test_captivity import join, ticks, flat_spot               # noqa: E402

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def held(slots):
    """What is in these slots, slot by slot: [(key, count)] (None: empty)."""
    return [(it["k"], it["n"]) if it else None for it in slots]


def total(*lists):
    out = {}
    for L in lists:
        for it in L:
            if it:
                out[it["k"]] = out.get(it["k"], 0) + it["n"]
    return out


# ------------------------------------------------------------------------------------------------ in one process
def inside(data):
    from sentient.app import App
    from sentient.ai import nav
    from sentient.items import items as I
    from sentient.persist import writer
    from sentient.world import blocks as B
    KID = B.KIT_ID
    app = App(ROOT, data)
    app.settings["llm"]["enabled"] = False
    app.settings["gameplay"]["autosave_minutes"] = 0          # (this test saves when it says so)
    app.new_world({"name": "Chests", "seed": 77, "size": 1024})
    while not (app.job.get("done") or app.job.get("error")):
        time.sleep(0.2)
    s, conn, ws = join(app, 3)
    name = os.path.basename(s.dir)
    p, w = s.player, s.world
    p.body.god = True
    houses = [((e["x0"] + e["x1"]) // 2, (e["z0"] + e["z1"]) // 2) for e in s.townreg.by_key.values() if "x0" in e]
    spot = flat_spot(w, B, nav, p.pos[0], p.pos[2], 8, houses)
    if not check(spot is not None, "a floor to set chests on (%s)" % (spot,)):
        return
    fx, fy, fz = [int(v) for v in spot]
    p.pos = [fx + 0.5, float(fy), fz + 0.5]
    here = list(p.pos)

    def reload(why):
        """Save & quit, and the world loaded again: a new session, as after starting the program again."""
        nonlocal s, conn, ws, p, w
        app.unload()
        writer.flush()
        app.load_world(name)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.1)
        s, conn, ws = join(app, 3)
        p, w = s.player, s.world
        p.body.god = True
        p.pos = list(here)
        return why

    def op(o, a, b=None, n=None):
        s._handle(conn, {"t": "inv", "op": o, "a": a, "b": b, "n": n})

    def open_(c):
        p.pos = [c[0] + 0.5, float(c[1]), c[2] - 1.0]
        s.interact.open_container(conn, c[0], c[1], c[2], w.get(*c))
        return w.get_tile(*c)["inv"]

    # -- containers of every sort, set down by the player
    kinds = [B.bid("chest"), B.bid("barrel"), KID["cupboard"], KID["wardrobe"], KID["shelf"], KID["strongbox"]] if "strongbox" in KID else \
        [B.bid("chest"), B.bid("barrel")] + [v for k, v in KID.items() if B.CONTAINER[v] and not B.IS_STATION[v]][:4]
    kinds = [k for k in kinds if B.CONTAINER[k]]
    cells = []
    for i, bid in enumerate(kinds):
        c = (fx - 3 + i * 2, fy, fz + 2)
        for yy in (0, 1, 2):
            w.set(c[0], c[1] + yy, c[2], 0, 0, ("player", p.id))
        inst = I.piece(bid, 0, 1) if B.BLOCKS[bid].get("kit") else I.make("b:" + B.BLOCKS[bid]["name"], 1)
        if s.place_block(c[0], c[1], c[2], bid, inst, 0.0, 1, actor=("player", p.id), actor_pos=(fx + 0.5, fy, fz - 4)):
            cells.append(c)
    check(len(cells) >= 3, "%d kinds of container set down (%s)" % (len(cells), ", ".join(B.BLOCKS[w.get(*c)]["label"] for c in cells)))

    def fill_pack():
        for i in range(p.inv.size):
            p.inv.slots[i] = None
        for i, (k, n) in enumerate((("bread", 9), ("iron_ingot", 20), ("candle", 7), ("rope", 3), ("apple", 12), ("coal", 31), ("nails", 40), ("paper", 5))):
            p.inv.slots[9 + i] = I.make(k, n)

    # -- 1. filled, saved, loaded
    fill_pack()
    for j, c in enumerate(cells):
        inv = open_(c)
        size = len(inv)
        op("xfer", "i:%d" % (9 + j % 8), "c:0", 2)                         # (dragged, two of a stack)
        op("xfer", "i:%d" % (9 + (j + 1) % 8), "c:%d" % (size - 1), 1)
    was = {c: held(w.get_tile(*c)["inv"]) for c in cells}
    pack = held(p.inv.slots)
    check(all(any(v) for v in was.values()), "something put into every one of them")
    reload("first")
    check({c: held((w.get_tile(*c) or {}).get("inv") or ()) for c in cells} == was, "after a reload every one holds what was put into it")
    check(held(p.inv.slots) == pack, "and the pack holds the rest")

    # -- 2. the world has been saved (or just read from disk): now more goes in, and some of it out.  This is what was lost
    s.entities.items.clear()
    sum0 = total(p.inv.slots, *[w.get_tile(*c)["inv"] for c in cells])
    s.save()
    for j, c in enumerate(cells):
        inv = open_(c)
        op("xfer", "i:%d" % (9 + j % 8), "c:1", 1)
        op("quick", "i:%d" % (9 + (j + 3) % 8))                             # (shift-click: the whole stack)
        op("xfer", "c:0", "c:2", 1) if len(inv) > 2 else None               # (moved about inside it)
        if j % 2:
            op("quick", "c:%d" % (len(inv) - 1))                            # (shift-clicked back into the pack)
    first = cells[0]
    open_(first)
    n0 = len(s.entities.items)
    op("drop_ref", "c:1", None, 1)                                          # (thrown out of the window onto the floor)
    check(len(s.entities.items) == n0 + 1, "one thrown out of the window onto the floor")
    was = {c: held(w.get_tile(*c)["inv"]) for c in cells}
    reload("second")
    now = {c: held((w.get_tile(*c) or {}).get("inv") or ()) for c in cells}
    for c in cells:
        check(now[c] == was[c], "%s: what was put in after a save is still in it%s" % (B.BLOCKS[w.get(*c)]["label"], "" if now[c] == was[c] else " - lost: %s, was %s" % (
            [q for q in now[c] if q], [q for q in was[c] if q])))
    sum1 = total(p.inv.slots, [e.item for e in s.entities.items.values() if e.item["k"] in sum0], *[w.get_tile(*c)["inv"] for c in cells])
    check(sum0 == sum1, "nothing lost, nothing twice, in the chests, the pack and on the floor (%s)" % ({k: (sum0.get(k), sum1.get(k)) for k in set(sum0) | set(sum1) if sum0.get(k) != sum1.get(k)} or "all counted"))

    # -- 3. walked away and come back: the chunk goes to disk and is read again
    s.save()
    inv = open_(first)
    op("quick", "i:%d" % next(i for i in range(9, 36) if p.inv.slots[i]))
    was1 = held(w.get_tile(*first)["inv"])
    w.unload_far([(first[0] // 16 + 400, first[2] // 16 + 400)], 2)
    check(w.get_chunk(first[0] >> 4, first[2] >> 4) is None, "far away its chunk is put away")
    w.wait_chunk(first[0] >> 4, first[2] >> 4, 30)
    check(held((w.get_tile(*first) or {}).get("inv") or ()) == was1, "back again it holds what was put in before leaving")

    # -- 3b. an autosave is made a little at a time, and one goes on moving things meanwhile.  What is on the disk then is of one moment
    from sentient.world.chunk import Chunk
    fill_pack()
    s.entities.items.clear()
    for c in cells:
        w.wait_chunk(c[0] >> 4, c[2] >> 4, 30)
        open_(c)
        op("quick", "c:0")
    s.save()
    writer.flush()
    all_ = total(p.inv.slots, *[w.get_tile(*c)["inv"] for c in cells])
    k = 0
    for _ in s._autosave():
        c = cells[k % len(cells)]
        inv = open_(c)
        j = next((i for i in range(9, 36) if p.inv.slots[i]), None)
        if k % 3 < 2 and j is not None:
            op("xfer", "i:%d" % j, "c:%d" % (k % 2), 1)                         # (one into a chest ...)
        elif any(inv):
            op("quick", "c:%d" % next(i for i, it in enumerate(inv) if it))     # (... or a stack out of it)
        k += 1
    writer.flush()

    def on_disk(c):
        with open(w._chunk_path(c[0] >> 4, c[2] >> 4), "rb") as f:
            ch = Chunk.from_save(f.read())
        return next(t["inv"] for t in ch.tiles.values() if t.get("inv") is not None and held(t["inv"]) == held(w.get_tile(*c)["inv"]))
    with open(os.path.join(s.dir, "player.json"), encoding="utf-8") as f:
        pack_ = json.load(f)["inv"]
    with open(os.path.join(s.dir, "entities.json"), encoding="utf-8") as f:
        floor = [e["item"] for e in json.load(f)]
    try:
        kept = total(pack_["slots"] if isinstance(pack_, dict) else pack_, floor, *[on_disk(c) for c in cells])
    except StopIteration:
        kept = "a chest on the disk is not as it was at the end"
    check(k > 12 and kept == all_ and total(p.inv.slots, *[w.get_tile(*c)["inv"] for c in cells]) == all_,
          "things moved about in all %d steps of an autosave: on the disk each of them is in one place%s" % (k, "" if kept == all_ else " (%s, was %s)" % (kept, all_)))

    # -- 4. a container changed in place by something that says nothing about it
    s.save()
    check(s.world.save() == 0, "a world nothing has changed in has nothing to save")
    w.get_tile(*first)["inv"][-1] = I.make("gem_ruby", 1)
    check(s.world.save() == 1, "a container changed behind the world's back is found when saving")
    reload("fourth")
    check(held(w.get_tile(*first)["inv"])[-1] == ("gem_ruby", 1), "and kept")

    # -- 5. somebody else's cupboard, stocked when it is first opened: what was taken stays taken, what was left stays left
    found = None
    for e in s.townreg.by_key.values():
        for a in e.get("anchors", ()):
            c = tuple(int(v) for v in a["p"])
            bid = w.get(*c)
            if bid and B.CONTAINER[bid] and not B.IS_STATION[bid] and not (w.get_tile(*c) or {}).get("inv") and B.CONTAINER[bid] >= 4:
                t = s.interact._container(*c)
                if t and any(t["inv"]) and None in t["inv"]:
                    found = c
                    break
        if found:
            break
    if check(found is not None, "a stocked container in a house (%s)" % (found,)):
        s.save()
        inv = open_(found)
        i = next(k for k, it in enumerate(inv) if it)
        op("quick", "c:%d" % i)
        op("xfer", "i:%d" % next(k for k in range(9, 36) if p.inv.slots[k]), "c:%d" % inv.index(None), 1)
        was2 = held(w.get_tile(*found)["inv"])
        reload("fifth")
        w.wait_chunk(found[0] >> 4, found[2] >> 4, 30)
        check(held(w.get_tile(*found)["inv"]) == was2, "what was taken out of it is gone from it, what was left in it is there")

    # -- 6. in a building the town is at work on
    site = building_site(s, B)
    if check(site is not None, "a building under way"):
        tid, proj, c = site
        inst = I.make("b:chest", 1)
        for yy in (0, 1):
            w.set(c[0], c[1] + yy, c[2], 0, 0, ("player", p.id))
        check(s.place_block(c[0], c[1], c[2], B.bid("chest"), inst, 0.0, 1, actor=("player", p.id), actor_pos=(c[0] + 5, c[1], c[2])), "a chest set down inside it")
        p.inv.slots[9] = I.make("bread", 5)
        open_(c)
        op("xfer", "i:9", "c:3", 5)
        reload("sixth")
        w.wait_chunk(c[0] >> 4, c[2] >> 4, 30)
        ticks(s, 3)                                                        # (what the crews did is laid into a chunk as it arrives)
        check(w.get(*c) == B.bid("chest"), "after a reload it stands there still")
        check(held((w.get_tile(*c) or {}).get("inv") or [None] * 4)[3] == ("bread", 5), "with what is in it")
        # the crew comes to that cell: it goes round it
        w.set(c[0], c[1], c[2], 0, 0, ("construction", tid))
        check(w.get(*c) == B.bid("chest") and held(w.get_tile(*c)["inv"])[3] == ("bread", 5), "no crew clears it away")
        # emptied, it is a box like any other
        open_(c)
        op("quick", "c:3")
        w.set(c[0], c[1], c[2], 0, 0, ("construction", tid))
        check(w.get(*c) == 0, "empty, it may go")
        # finished while nobody was near: only what was built since the chunk was saved is laid into it
        st = s.townreg.state[tid]
        pr = next((q for q in st["projects"] if q.get("key") == proj["key"]), None)
        if check(pr is not None, "the building goes on"):
            far = later_cell(s, pr)
            w.set(c[0], c[1], c[2], B.bid("bookshelf"), 0, ("player", p.id))
            s.save()
            w.unload_far([(c[0] // 16 + 400, c[2] // 16 + 400)], 2)
            was_at = pr["progress"]
            s.townreg.advance_project(tid, pr, 40)                         # (the crew goes on with nobody near: nothing of it is laid yet)
            check(pr["progress"] > was_at, "the crew goes on while nobody is near (%d, %d of %d)" % (was_at, pr["progress"], len(s.townreg.project_order(pr)[0])))
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    ch = w.wait_chunk((c[0] >> 4) + dx, (c[2] >> 4) + dz, 30)
                    ch.dirty = True
            s.save()                                                       # (saved the moment it arrives, before anything is laid into it ...)
            w.unload_far([(c[0] // 16 + 400, c[2] // 16 + 400)], 2)
            for dx in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    w.wait_chunk((c[0] >> 4) + dx, (c[2] >> 4) + dz, 30)   # (... and read again)
            ticks(s, 3)
            check(w.get(*c) == B.bid("bookshelf"), "what the player set down in it before the save is not taken for a mistake")
            if far is not None:
                q, bid = far
                ch = w.get_chunk(q[0] >> 4, q[2] >> 4)
                check(w.get(*q) not in (None, 0), "and what was built meanwhile stands (%s at %s: %s; its chunk %s, marks %s)" % (B.BLOCKS[bid]["name"], q, w.get(*q), ch and ch.touched, ch and ch.marks))
    p.pos = list(here)
    app.unload()
    writer.flush()


def building_site(s, B):
    """(town id, project, a free cell of it already passed by the crew where the design wants air) - its chunks loaded."""
    from sentient.build.blueprint import rotate_xz
    reg, w = s.townreg, s.world
    px, pz = s.player.pos[0], s.player.pos[2]
    for t in sorted((q for q in s.towns if not q.get("destroyed") and q["id"] in reg.state), key=lambda q: abs(q["x"] - px) + abs(q["z"] - pz)):
        tid, st = t["id"], reg.state[t["id"]]
        lots = [e for e in reg.buildings.get(tid, []) if e.get("status") in ("lot", "ruin") and e.get("kind") not in ("mega", "plaza", "graveyard")]
        st["stock"].update({k: 99999.0 for k in ("wood", "stone", "goods", "ore", "cloth", "food")})
        for lot in lots[:4]:
            pr = next((q for q in st.get("projects", ()) if q.get("plot") and q.get("kind") != "addition"), None)
            if pr is None and reg.commission(tid, lot["key"], "nobody") is not None:
                pr = next((q for q in st.get("projects", ()) if q.get("plot") and q.get("kind") != "addition"), None)
            if pr is None:
                continue
            order, bp = reg.project_order(pr)
            plot = pr["plot"]
            if pr.get("y") is None:
                pr["y"] = reg.project_y(tid, pr)
            for cx in range((plot["x0"] >> 4) - 1, (plot["x1"] >> 4) + 2):
                for cz in range((plot["z0"] >> 4) - 1, (plot["z1"] >> 4) + 2):
                    w.wait_chunk(cx, cz, 40)
            reg.advance_project(tid, pr, len(order) // 2 - pr["progress"], place=True)
            solid = {(x, y, z) for (x, y, z, bid, meta) in order if bid}
            for (x, y, z, bid, meta) in order[:pr["progress"]]:
                if bid or (x, y - 1, z) not in solid or (x, y + 1, z) in solid:
                    continue
                rx, rz = rotate_xz(x, z, bp.w, bp.d, plot["rot"])
                c = (plot["x0"] + rx, pr["y"] + y, plot["z0"] + rz)
                if w.get(*c) == 0 and w.get(c[0], c[1] + 1, c[2]) == 0 and w.get(c[0], c[1] - 1, c[2]):
                    return tid, pr, c
            st["projects"].remove(pr)
    return None


def later_cell(s, pr):
    """(cell, block) of something solid the next forty steps of a project lay."""
    from sentient.build.blueprint import rotate_xz
    from sentient.world import blocks as B
    order, bp = s.townreg.project_order(pr)
    for (x, y, z, bid, meta) in order[pr["progress"]:pr["progress"] + 40]:
        if bid and B.SOLID[bid]:
            rx, rz = rotate_xz(x, z, bp.w, bp.d, pr["plot"]["rot"])
            c = (pr["plot"]["x0"] + rx, pr["y"] + y, pr["plot"]["z0"] + rz)
            if s.world.get(*c) == 0:
                return c, bid
    return None


# ------------------------------------------------------------------------------------------------ the program itself
class Browser:
    """As much of a browser as this takes: a WebSocket to the game."""

    def __init__(self, port):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        self.s.sendall(("GET /ws HTTP/1.1\r\nHost: 127.0.0.1:%d\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n"
                        "Origin: http://127.0.0.1:%d\r\n\r\n" % (port, key, port)).encode())
        self.buf = b""
        while b"\r\n\r\n" not in self.buf:
            self.buf += self.s.recv(65536)
        head, self.buf = self.buf.split(b"\r\n\r\n", 1)
        assert b" 101 " in head.split(b"\r\n")[0], head[:200]

    def send(self, m):
        d = json.dumps(m).encode()
        mask = os.urandom(4)
        head = bytes([0x81]) + (bytes([0x80 | len(d)]) if len(d) < 126 else bytes([0x80 | 126]) + struct.pack(">H", len(d)))
        self.s.sendall(head + mask + bytes(b ^ mask[i & 3] for i, b in enumerate(d)))

    def _need(self, n):
        while len(self.buf) < n:
            d = self.s.recv(1 << 20)
            if not d:
                raise EOFError
            self.buf += d
        out, self.buf = self.buf[:n], self.buf[n:]
        return out

    def recv(self):
        while True:
            a, b = self._need(2)
            n = b & 127
            if n == 126:
                n = struct.unpack(">H", self._need(2))[0]
            elif n == 127:
                n = struct.unpack(">Q", self._need(8))[0]
            d = self._need(n)
            if a & 15 == 1:
                return json.loads(d)

    def until(self, t, timeout=40.0, want=lambda m: True):
        end = time.time() + timeout
        while time.time() < end:
            m = self.recv()
            if m.get("t") == t and want(m):
                return m
        raise TimeoutError(t)


def api(port, path, body=None):
    r = urllib.request.Request("http://127.0.0.1:%d/api/%s" % (port, path), None if body is None else json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=60) as q:
        return json.loads(q.read())


def start(data, port):
    pr = subprocess.Popen([sys.executable, os.path.join(ROOT, "main.py"), "--no-browser", "--port", str(port), "--data", data], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, cwd=ROOT)
    for _ in range(200):
        try:
            api(port, "state")
            return pr
        except OSError:
            time.sleep(0.1)
    raise RuntimeError("the program did not start")


def load(port, name):
    api(port, "load", {"dir": name})
    while True:
        st = api(port, "state")
        if st.get("job") and st["job"].get("done") and st["session"]:
            return
        time.sleep(0.2)


def ground(port):
    """The chunks round the player, fetched as a browser fetches them."""
    pos = api(port, "debug/probe")["player"]
    for dx in (-1, 0, 1):
        for dz in (-1, 0, 1):
            for _ in range(20):
                try:
                    with urllib.request.urlopen("http://127.0.0.1:%d/chunk?cx=%d&cz=%d&wait=5" % (port, (int(pos[0]) >> 4) + dx, (int(pos[2]) >> 4) + dz), timeout=60) as q:
                        if q.status == 200 and len(q.read()) > 1000:
                            break
                except OSError:
                    pass
                time.sleep(0.3)


def restart(data):
    """The program started, a chest filled, the program told to stop; started again: the chest."""
    with socket.socket() as q:
        q.bind(("127.0.0.1", 0))
        port = q.getsockname()[1]
    pr = start(data, port)
    try:
        name = api(port, "saves")["saves"][0]["dir"]
        load(port, name)
        b = Browser(port)
        b.send({"t": "join"})
        b.until("ents")
        ground(port)
        b.send({"t": "creative", "on": True})
        b.send({"t": "creative_give", "k": "b:chest", "n": 1})
        slots = b.until("inv", want=lambda m: any(it and it["k"] == "b:chest" for it in m["inv"]["slots"]))["inv"]["slots"]
        at = next(i for i, it in enumerate(slots) if it and it["k"] == "b:chest")
        if at >= 9:
            b.send({"t": "inv", "op": "xfer", "a": "i:%d" % at, "b": "i:0"})
            at = 0
        b.send({"t": "hotbar", "i": at})
        pos = api(port, "debug/probe")["player"]
        cell = None
        # (beside you and not where you stand: a chest is opened from right next to it - interact.py _beside)
        off = lambda q: max(abs(int(pos[0] // 1) + q[0] + 0.5 - pos[0]) - 0.5, 0.0) ** 2 + max(abs(int(pos[2] // 1) + q[1] + 0.5 - pos[2]) - 0.5, 0.0) ** 2
        for dx, dz in sorted(((x, z) for x in range(-2, 3) for z in range(-2, 3) if 0.35 ** 2 < off((x, z)) < 1.4 ** 2), key=off):
            for dy in (0, 1, -1):
                c = [int(pos[0] // 1) + dx, int(pos[1] // 1) + dy, int(pos[2] // 1) + dz]
                got = api(port, "debug/probe?cells=%d,%d,%d;%d,%d,%d" % (c[0], c[1], c[2], c[0], c[1] - 1, c[2]))["blocks"]
                if got[0][3] == 0 and got[1][3]:
                    cell = c
                    break
            if cell:
                break
        if not check(cell is not None, "the program runs; somewhere to put a chest (%s, near %s)" % (cell, pos)):
            return
        b.send({"t": "place", "x": cell[0], "y": cell[1], "z": cell[2], "face": 1, "pos": pos})
        time.sleep(0.6)
        b.send({"t": "use_block", "x": cell[0], "y": cell[1], "z": cell[2]})
        m = b.until("container")
        check(m["pos"] == cell and not any(m["inv"]), "a chest set down and opened: empty")
        for k, n in (("bread", 3), ("iron_ingot", 16), ("gem_ruby", 1)):
            b.send({"t": "creative_give", "k": k, "n": n})
        slots = b.until("inv", want=lambda m: any(it and it["k"] == "gem_ruby" for it in m["inv"]["slots"]))["inv"]["slots"]
        slot = {it["k"]: i for i, it in enumerate(slots) if it}
        b.send({"t": "inv", "op": "quick", "a": "i:%d" % slot["bread"]})
        b.until("container", want=lambda m: any(it and it["k"] == "bread" for it in m["inv"]))
        api(port, "save", {})                                              # (an autosave: from here on it used to forget)
        b.send({"t": "inv", "op": "xfer", "a": "i:%d" % slot["iron_ingot"], "b": "c:7"})
        b.send({"t": "inv", "op": "quick", "a": "i:%d" % slot["gem_ruby"]})
        m = b.until("container", want=lambda m: any(it and it["k"] == "gem_ruby" for it in m["inv"]))
        was = held(m["inv"])
        check(set(total(m["inv"])) == {"bread", "iron_ingot", "gem_ruby"}, "filled, before and after a save: %s" % total(m["inv"]))
        pr.send_signal(signal.SIGTERM)                                     # (the window closed)
        pr.wait(60)
        pr = start(data, port)
        load(port, name)
        b = Browser(port)
        b.send({"t": "join"})
        b.until("ents")
        ground(port)
        b.send({"t": "use_block", "x": cell[0], "y": cell[1], "z": cell[2]})
        try:
            m = b.until("container", 20)
        except (TimeoutError, EOFError, OSError):
            m = {"inv": []}
        check(held(m["inv"]) == was, "the program started again: the chest holds it all, slot by slot (%s)" % total(m["inv"]))
        api(port, "quit", {})
    finally:
        pr.send_signal(signal.SIGTERM)
        try:
            pr.wait(30)
        except subprocess.TimeoutExpired:
            pr.kill()


def main():
    t0 = time.time()
    data = tempfile.mkdtemp(prefix="chests_")
    try:
        inside(data)
        restart(data)
    finally:
        shutil.rmtree(data, ignore_errors=True)
    print("---- %s in %.0f s" % ("ALL OK" if not FAILS else "%d FAILED: %s" % (len(FAILS), FAILS), time.time() - t0), flush=True)
    sys.stdout.flush()
    os._exit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
