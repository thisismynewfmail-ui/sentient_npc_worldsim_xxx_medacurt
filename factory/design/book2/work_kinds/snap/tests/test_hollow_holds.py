"""The Hollow's mobile holds (sentient/hollow/holds.py), checked in a world with hives:

  * the Tow Tether: clamped on an adult woman by one of a hive's Reapers - everything she carried is gone, her clothes
    are kept, she is on it (the 'tethered' action, in a mood of her own), and nothing else can start while it holds;
    the snapshot carries `lead`;
  * led on a long walk with turns behind a walking holder she is never more than the cord's length and its slack away
    (and never inside a wall);
  * knocked out, she is slung in the grav-field about a metre behind the holder's back and a metre up, and stays there
    as it walks (the snapshot's hold says "sling"); she comes round slung, and a while later is set down and led;
  * a locked door on the way, swung shut behind the holder: it opens for her as the cord pulls her through, and is shut
    and locked again once she is through; and she is dragged through the hive's own gate, into the hive;
  * the holder killed: the cord falls slack - she is her own again (loose, and it leaves its mark on her);
  * the Thrall Crown: clamped on, it walks her to a free loom seat (or the wheel) and the device takes her, the crown
    kept on; hungry, it walks her to the Nutrient Vine and she eats; her will outgrowing its grip she breaks through
    until a pulse (fx, the snapshot's crown[1]); prised off by the player she convulses, is dazed and sedated (the inert
    crown in the player's pack); with the hive's power gone the crowns go slack;
  * lifted in a ship's beam she cries out and the snapshot's hold says she struggles (limp once out cold);
  * someone on a tether comes back into the world led again once her holder is back; a tether and a crown survive a
    save and reload;
  * no errors.

    python tests/test_hollow_holds.py [seed]
"""
import json
import math
import os
import random
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

FAILS = []
L_SLACK = 4.2 + 1.2 + 0.35        # the cord, its slack, and a margin for one tick of the holder's stride


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


class FakeWS:
    """Keeps the effects broadcast to the browser (the rest is dropped)."""
    def __init__(self):
        self.fx = []

    def send_json(self, m):
        if isinstance(m, dict) and m.get("t") == "fx":
            self.fx.append(m)

    def send_text(self, t):
        if '"fx"' not in t:
            return
        try:
            m = json.loads(t)
        except ValueError:
            return
        if m.get("t") == "fx":
            self.fx.append(m)
            if len(self.fx) > 2000:
                del self.fx[:1000]


def ticks(s, n, each=None):
    for i in range(n):
        if each is not None:
            each()
        s._tick(0.05)


def load_chunks(s, x, z, r=5):
    w = s.world
    cx, cz = int(x) >> 4, int(z) >> 4
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.request(cx + dx, cz + dz)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            w.wait_chunk(cx + dx, cz + dz, 60)


class Walker:
    """Moves an alien holder along a polyline at a walking pace, every tick before the world's tick (its own brain kept
    out of it): a holder that walks its own way, turns and all, whatever the woman on its cord does."""
    def __init__(self, mgr, a, path, speed=1.7):
        self.mgr, self.a, self.path, self.speed = mgr, a, list(path), speed
        self.i = 0
        self.pos = list(self.path[0]) if self.path else list(a.pos)

    def done(self):
        return self.i >= len(self.path) - 1

    def __call__(self):
        a = self.a
        br = self.mgr.brains.get(a.id)
        if br is not None:
            br.current = None
            br.interrupt = None
        a.next_think = 1e18
        step = self.speed * 0.05
        p0 = list(self.pos)
        while step > 0 and self.i < len(self.path) - 1:
            q = self.path[self.i + 1]
            dd = math.dist(p0, q)
            if dd <= step:
                step -= dd
                p0 = list(q)
                self.i += 1
            else:
                t = step / dd
                p0 = [p0[0] + (q[0] - p0[0]) * t, p0[1] + (q[1] - p0[1]) * t, p0[2] + (q[2] - p0[2]) * t]
                step = 0.0
        dx, dz = p0[0] - a.pos[0], p0[2] - a.pos[2]
        if abs(dx) + abs(dz) > 1e-4:
            a.yaw = math.atan2(-dx, -dz)
        a.pos = list(p0)
        a.vel = [0.0, 0.0, 0.0]
        self.pos = list(p0)


def cells_path(nav, w, cells):
    out = []
    for i in range(len(cells) - 1):
        pp = nav.find_path(w, tuple(cells[i]), tuple(cells[i + 1]), max_nodes=20000)
        if not pp:
            return None
        out += [(q[0] + 0.5, q[3], q[2] + 0.5) for q in (pp if not out else pp[1:])]
    return out


def outside_walk(nav, w, hive, start, rng, legs=8):
    """A long walk with turns outside the hive's gate (away from its walls): waypoints joined by real paths."""
    g = hive["a"]["gate_out"]
    ox, oz = g[0] - hive["x"], g[2] - hive["z"]
    ln = math.hypot(ox, oz) or 1.0
    ux, uz = ox / ln, oz / ln
    vx, vz = -uz, ux
    cur = nav.nearest_standable(w, int(math.floor(start[0])), int(math.floor(start[1] + 0.05)), int(math.floor(start[2])), 2)
    path = [(start[0], start[1], start[2])]
    for _ in range(legs):
        for _try in range(14):
            a = rng.uniform(7.0, 22.0)
            b = rng.uniform(-15.0, 15.0)
            tx, tz = int(g[0] + ux * a + vx * b), int(g[2] + uz * a + vz * b)
            y = w.surface_y(tx, tz)
            if y is None:
                continue
            wp = nav.nearest_standable(w, tx, y + 1, tz, 3)
            if not wp or math.dist(wp, cur) < 7.0:
                continue
            pp = nav.find_path(w, cur, wp, max_nodes=20000)
            if pp and len(pp) > 4:
                path += [(q[0] + 0.5, q[3], q[2] + 0.5) for q in pp[1:]]
                cur = wp
                break
    return path


def turns(path):
    """How many times a path changes its heading by more than 40 degrees (over a couple of metres)."""
    n = 0
    last = None
    for i in range(4, len(path), 4):
        dx, dz = path[i][0] - path[i - 4][0], path[i][2] - path[i - 4][2]
        if abs(dx) + abs(dz) < 0.5:
            continue
        h = math.atan2(dz, dx)
        if last is not None:
            dh = abs((h - last + math.pi) % (2 * math.pi) - math.pi)
            if dh > math.radians(40):
                n += 1
        last = h
    return n


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.ai import nav
    from sentient.ai import actions as A
    from sentient.items import items as I
    from sentient.world import blocks as B
    from sentient.persist import writer
    from sentient.hollow import holds as HO
    from sentient.hollow import hooks as HK
    data = tempfile.mkdtemp(prefix="hollow_holds_")
    t0 = time.time()
    rng = random.Random(seed)
    app = None
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.new_world({"name": "Holds", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H = s.hollow
        for i in range(600):
            s._tick(0.05)
            if H.rolled and H.hives and i > 50:
                break
        mgr = s.npcs
        w = s.world
        p = s.player
        p.body.immortal = True              # (a guard or a woman's kin may take a swing at anyone near: not this test's business)

        def score(h):
            free = sum(1 for k in ("loom", "dynamo") for d in H.devices.devices_of(h, k) if H.devices.free_slot(d) is not None)
            return (1 if H.devices.devices_of(h, "vine") else 0, free)
        hives = sorted(H.hives.values(), key=score, reverse=True)
        check(bool(hives) and score(hives[0])[0] == 1 and score(hives[0])[1] > 0,
              "a hive with a free loom seat or wheel place and a Nutrient Vine (%d hives)" % len(hives))
        if not hives:
            return 1
        hive = hives[0]
        a = hive["a"]
        g = a["gate_out"]
        # the player looks on from above the gate (out of everyone's way: people step aside from the player's body)
        p.pos = [g[0] + 0.5, g[1] + 6.0, g[2] + 0.5]
        load_chunks(s, p.pos[0], p.pos[2])
        ticks(s, 100)

        def woman_at(pos):
            """An adult woman of a town, brought into the world at pos (not one of the hive's)."""
            cands = []
            for nid, sm in mgr.index.items():
                if sm.get("alive") and sm.get("sex") == "f" and 20 <= sm.get("age", 0) <= 55 and not sm.get("ax") \
                        and nid not in mgr.active and sm.get("state") != "capsule":
                    cands.append((0 if sm.get("town") == hive.get("near") else 1, nid))
            cands.sort()
            for _, nid in cands[:60]:
                n = mgr.activate(nid, at=list(pos))
                if n is not None:
                    return n
            return None

        def unit(*castes):
            for caste in castes:
                for nid in hive["units"]:
                    o = mgr.active.get(nid)
                    if o is not None and o.alive and mgr.index[nid].get("hcaste") == caste and not getattr(o, "_used", False):
                        o._used = True
                        return o
            return None

        def snap(n):
            for e in mgr.snapshots(p.pos):
                if e["id"] == n.id:
                    return e
            return {}

        def cur(n):
            br = mgr.brains.get(n.id)
            return br.current.name if br and br.current else None

        def walled(n):
            """Her body inside something solid at chest height (a wall, not a snow layer underfoot)."""
            return nav.collides(w, [n.pos[0], n.pos[1] + 0.55, n.pos[2]], 0.25, 1.0)

        # ============================================================ the tow tether
        ux, uz = g[0] - hive["x"], g[2] - hive["z"]
        ln = math.hypot(ux, uz) or 1.0
        ux, uz = ux / ln, uz / ln
        c = nav.nearest_standable(w, int(g[0] + ux * 6), g[1], int(g[2] + uz * 6), 3)
        n = woman_at([c[0] + 0.5, c[1], c[2] + 0.5])
        check(n is not None, "an adult woman of a town comes into the world outside the hive's gate")
        if n is None:
            return 1
        for k in ("bread", "knife", "copper_coin", "apple"):
            if k in I.ITEMS:
                n.inv.add(I.make(k))
        n.wallet = 12.0
        items0 = [it["k"] for it in n.inv.slots if it and not str(it.get("k", "")).startswith("cloth:")]
        outfit0 = json.dumps(n.outfit, sort_keys=True)
        reaper = unit("reaper", "keeper", "sentinel")
        check(reaper is not None, "one of the hive's Reapers is in the world")
        if reaper is None:
            return 1
        c2 = nav.nearest_standable(w, c[0] + 1, c[1], c[2], 2) or c
        reaper.pos = [c2[0] + 0.5, nav.surface(w, *c2) or c2[1], c2[2] + 0.5]
        ok = HO.tether_on(H, n, reaper.id)
        tet = n.d.get("tether") or {}
        check(ok and tet.get("by") == reaper.id and abs(tet.get("len", 0) - 4.2) < 1e-6 and not tet.get("sling"),
              "the tow tether clamps on: held by the Reaper, a 4.2 m cord, awake (%s)" % tet)
        check(cur(n) == "tethered", "she is on it: the 'tethered' action (%s, %s)" % (cur(n), tet.get("m")))
        left = [it["k"] for it in n.inv.slots if it and not str(it.get("k", "")).startswith("cloth:")]
        check(items0 and not left and n.d.get("wallet", 0) == 0 and json.dumps(n.outfit, sort_keys=True) == outfit0,
              "everything she carried is stripped at once (%s -> %s, purse %.0f) and her clothes are kept" % (items0, left, n.d.get("wallet", 0)))
        check((n.d.get("taken") or {}).get("hive") == hive["id"], "and she is the hive's now (taken: %s)" % (n.d.get("taken") or {}).get("stage"))
        br = mgr.brains[n.id]
        check(not HK.switch_ok(n, A.Wander()) and not br.switch(A.Wander(), mgr) and cur(n) == "tethered"
              and HK.switch_ok(n, HO.Tethered(holder=reaper.id)),
              "the hold's gate: nothing else starts while the cord holds (a stroll is refused, the tether's action allowed)")
        e = snap(n)
        check(e.get("lead") == [reaper.id, 4.2, 0], "the snapshot's lead: [holder, length, sling] = %s" % e.get("lead"))
        fx = [m for m in ws.fx if m.get("kind") == "hollow_tether" and m.get("id") == n.id]
        check(bool(fx) and fx[-1].get("by") == reaper.id, "the browser hears of the tether (fx hollow_tether)")
        # a long walk with turns, the holder walking its own way at a walking pace
        path = outside_walk(nav, w, hive, reaper.pos, rng, legs=10)
        wk = Walker(mgr, reaper, path, 1.7)
        far = 0.0
        far_at = None
        wall = 0
        off_act = 0
        moods = set()
        spoke = set()
        steps = 0
        for i in range(1100):
            wk()
            s._tick(0.05)
            steps += 1
            d = math.hypot(n.pos[0] - reaper.pos[0], n.pos[2] - reaper.pos[2])
            if i > 30 and d > far:
                far, far_at = d, (i, [round(v, 2) for v in n.pos], [round(v, 2) for v in reaper.pos])
            if walled(n):
                wall += 1
            if cur(n) != "tethered":
                off_act += 1
            moods.add((n.d.get("tether") or {}).get("m"))
            if n.speech:
                spoke.add(n.speech)
            if wk.done():
                break
        check(len(path) > 60 and turns(path) >= 3, "the holder's walk is long and has turns (%d points, %d turns)" % (len(path), turns(path)))
        check(far <= L_SLACK, "led behind the walking holder she is never more than the cord and its slack away (%.2f m, at %s)"
              % (far, far_at))
        check(wall <= steps * 0.02, "and never inside a wall (%d of %d ticks)" % (wall, steps))
        check(off_act <= 2, "on the tether's action all the way (%d ticks off it; moods %s)" % (off_act, sorted(x for x in moods if x)))
        mems = n.mind.recall(kind="captive", n=8)
        check(bool(spoke) and bool(n.mind.thoughts) and any("tether" in (m.get("tags") or ()) for m in mems),
              "she speaks (%d lines, e.g. %r), thinks and remembers it" % (len(spoke), sorted(spoke)[:1]))
        # knocked out: the grav-field takes her
        n.body.effects.append(["sedation", 1.0, 16.0])
        for i in range(40):
            wk()
            s._tick(0.05)
            if (n.d.get("tether") or {}).get("sling"):
                break
        check(n.body.unconscious and (n.d.get("tether") or {}).get("sling"), "out cold on the cord: she is slung (sling %s)"
              % (n.d.get("tether") or {}).get("sling"))
        offs = []
        if wk.done():
            back = list(reversed(path))
            wk = Walker(mgr, reaper, back, 1.7)
        for i in range(160):
            wk()
            s._tick(0.05)
            dx, dz = n.pos[0] - reaper.pos[0], n.pos[2] - reaper.pos[2]
            offs.append((math.hypot(dx, dz), n.pos[1] - reaper.pos[1]))
        hor = sorted(o[0] for o in offs[10:])
        up = sorted(o[1] for o in offs[10:])
        mh, mu = hor[len(hor) // 2], up[len(up) // 2]
        # (about a metre behind its back and a metre up; where that is in the way - a bank, a wall - over its own last
        # steps instead, which lie higher than its feet on a slope and close behind it as it turns about)
        check(0.8 <= mh <= 1.2 and 0.95 <= mu <= 1.25 and hor[-1] < 1.8 and up[0] > 0.7 and up[-1] < 2.1,
              "slung behind the walking holder: %.2f m behind (%.2f-%.2f), %.2f m up (%.2f-%.2f)" % (mh, hor[0], hor[-1], mu, up[0], up[-1]))
        e = snap(n)
        check(e.get("lead") == [reaper.id, 4.2, 1] and (e.get("hold") or {}).get("k") == "sling" and e.get("pose") == "hold",
              "the snapshot: lead %s, hold %s" % (e.get("lead"), e.get("hold")))
        woke = None
        for i in range(900):
            wk()
            if wk.done():
                wk = Walker(mgr, reaper, list(reversed(wk.path)), 1.7)
            s._tick(0.05)
            if woke is None and not n.body.unconscious:
                woke = i
                e = snap(n)
                check((n.d.get("tether") or {}).get("sling") and (e.get("hold") or {}).get("k") == "sling",
                      "she comes round still slung (%r)" % n.speech)
            if woke is not None and not (n.d.get("tether") or {}).get("sling"):
                break
        check(woke is not None and not (n.d.get("tether") or {}).get("sling") and cur(n) == "tethered",
              "awake a while, she is set down and led again (%s ticks after she came round; %s)" % (i - (woke or 0), cur(n)))
        check(not walled(n), "set down on her feet, not in the ground")
        # a locked door on the way: the holder goes through and it swings shut behind it - the cord pulls her through
        # after it (the door opens for her) and it is shut and locked again once she is through
        # (on a patch of ground levelled for it outside the gate: a short wall of stone across the way, a door in it)
        x0, z0 = int(g[0] + ux * 16), int(g[2] + uz * 16)
        site = None
        if w.get_chunk(x0 >> 4, z0 >> 4) is not None:
            y0 = int(g[1])                       # (at the level of the gate: dug in or built up as the land lies)
            stone = B.bid("stone")
            for ddx in range(-4, 5):
                for ddz in range(-7, 8):
                    w.set(x0 + ddx, y0 - 2, z0 + ddz, stone, 0, ("test", None))
                    w.set(x0 + ddx, y0 - 1, z0 + ddz, stone, 0, ("test", None))
                    for dy in range(4):
                        w.set(x0 + ddx, y0 + dy, z0 + ddz, 0, 0, ("test", None))
            site = (x0, y0, z0, float(y0))
        if site is None:
            print("skip the door: no ground for a wall near the hive")
        else:
            x0, y0, z0, s0 = site
            stone, door = B.bid("stone"), B.bid("door_iron")
            for ddx in range(-3, 4):
                for dy in range(3):
                    if ddx == 0 and dy < 2:
                        w.set(x0, y0 + dy, z0, door, B.DOOR_LOCKED | (16 if dy else 0), ("test", None))
                    else:
                        w.set(x0 + ddx, y0 + dy, z0, stone, 0, ("test", None))
            pts = [(x0 + 0.5, s0, z0 - 5.5 + k * 0.5) for k in range(0, 25)]
            n.pos = [pts[0][0], pts[0][1] + 0.01, pts[0][2]]
            n.vel = [0.0, 0.0, 0.0]
            reaper.pos = list(pts[6])
            n.tow_rt["trail"] = [tuple(pts[6])]
            n.tow_rt["clear"] = None
            wk = Walker(mgr, reaper, pts[6:], 1.5)
            opened = False
            had = []
            shut = None
            far_d = 0.0
            for i in range(400):
                wk()
                s._tick(0.05)
                if i > 10:
                    far_d = max(far_d, math.hypot(n.pos[0] - reaper.pos[0], n.pos[2] - reaper.pos[2]))
                now_open = list((n.tow_rt or {}).get("opened") or [])
                if now_open:
                    opened = True
                    had = now_open
                elif had and shut is None:
                    shut = [(w.get_meta(x, y, z) & 4) == 0 and bool(w.get_meta(x, y, z) & B.DOOR_LOCKED) == lk for (x, y, z, lk) in had]
                if wk.done() and shut is not None and i > 60:
                    break
            check(opened and n.pos[2] > z0 + 1.0 and far_d <= L_SLACK and not walled(n),
                  "a locked door on the way, shut behind the holder: it opens for her and she is pulled through (%s; %.2f m past it;"
                  " never more than %.2f m behind)" % (opened, n.pos[2] - z0, far_d))
            check(bool(shut) and all(shut), "and it is shut and locked again once she is through (%s)" % shut)
            for ddx in range(-3, 4):
                for dy in range(3):
                    w.set(x0 + ddx, y0 + dy, z0, 0, 0, ("test", None))
        # into the hive behind it, through its gate (its own people come and go through it too)
        gi = a.get("gate_in")
        if gi:
            dx, dz = gi[0] - g[0], gi[2] - g[2]
            dl = math.hypot(dx, dz) or 1.0
            dx, dz = dx / dl, dz / dl
            pts = []
            for k in range(-8, 24):
                x, z = g[0] + 0.5 + dx * k * 0.5, g[2] + 0.5 + dz * k * 0.5
                cx_, cz_ = int(math.floor(x)), int(math.floor(z))
                for yy in (g[1], g[1] + 1, g[1] - 1, g[1] + 2, g[1] - 2):
                    r_ = nav.node_ok(w, cx_, yy, cz_)
                    if r_:
                        pts.append((x, r_[0], z))
                        break
                else:
                    pts = None
                    break
            if pts:
                n.pos = [pts[0][0], pts[0][1] + 0.01, pts[0][2]]
                n.vel = [0.0, 0.0, 0.0]
                reaper.pos = list(pts[4])
                n.tow_rt["trail"] = [tuple(pts[4])]
                n.tow_rt["clear"] = None
                wk = Walker(mgr, reaper, pts[4:], 1.5)
                far_g = 0.0
                for i in range(400):
                    wk()
                    s._tick(0.05)
                    if i > 20:
                        far_g = max(far_g, math.hypot(n.pos[0] - reaper.pos[0], n.pos[2] - reaper.pos[2]))
                    if wk.done() and i > 100:
                        break
                ticks(s, 40)
                check(H.inside(hive, n.pos) and far_g <= L_SLACK and not walled(n) and not (n.tow_rt or {}).get("opened"),
                      "dragged through the hive's gate behind it she is inside (%s), never far (%.2f m), the gate shut behind her"
                      % (H.inside(hive, n.pos), far_g))
            else:
                print("skip the gate: no straight way through it in this hive")
        # the holder killed: the cord falls slack
        ws.fx.clear()
        mgr._death(reaper, "killed in a test")
        ticks(s, 30)
        check(not n.d.get("tether") and cur(n) != "tethered" and HK.switch_ok(n, A.Wander()),
              "the holder dead: the tether is off and she is her own again (%s, %r)" % (cur(n), n.speech))
        check((n.d.get("taken") or {}).get("stage") == "loose" and "tether" in ((n.d.get("hollow_scar") or {}).get("kinds") or ()),
              "loose (the hive lost her) and it left its mark on her (hollow_scar %s)" % n.d.get("hollow_scar"))
        check(not snap(n).get("lead"), "and the snapshot has no lead")

        # ============================================================ the thrall crown
        cantor = hive.get("cantor")
        rb = a.get("ramp_bottom")
        free_devs = [d for d in H.devices.devices_of(hive, "loom") if H.devices.free_slot(d) is not None] or \
            [d for d in H.devices.devices_of(hive, "dynamo") if H.devices.free_slot(d) is not None]
        target = min(free_devs, key=lambda d: math.dist(d.get("stand") or d["a"], rb or d["a"]))
        st = target.get("stand") or target["a"]
        p.pos = [st[0] + 0.5, st[1] + 6.0, st[2] + 0.5]        # (above the hall, out of the way)
        load_chunks(s, p.pos[0], p.pos[2])
        ticks(s, 40)
        start = None
        for r_ in (9, 7, 11, 5, 13):
            for ang in range(0, 360, 30):
                cc = nav.nearest_standable(w, int(st[0] + math.cos(math.radians(ang)) * r_), st[1], int(st[2] + math.sin(math.radians(ang)) * r_), 2)
                if cc and cells_path(nav, w, [cc, st]):
                    start = cc
                    break
            if start:
                break
        check(start is not None, "a place in the hall some metres from a free %s seat" % target["kind"])
        if start is None:
            return 1
        sp = [start[0] + 0.5, (nav.surface(w, *start) or start[1]) + 0.01, start[2] + 0.5]
        n2 = woman_at(sp)
        ok = HO.crown_on(H, n2, hive, cantor)
        cr = n2.d.get("crown") or {}
        check(ok and cr.get("hive") == hive["id"] and cr.get("by") == cantor and 0 < cr.get("grip", 0) <= 1 and 0 <= cr.get("will", -1) <= 1,
              "the Thrall Crown clamps on (grip %.2f, her will %.2f from her willpower and courage)" % (cr.get("grip", 0), cr.get("will", 0)))
        check(cur(n2) == "crowned" and not HK.switch_ok(n2, A.Wander()) and not mgr.brains[n2.id].switch(A.Wander(), mgr)
              and HK.switch_ok(n2, HO.Crowned()) and not getattr(HO.Crowned, "ahold_ok", True),
              "under it: the 'crowned' action, and nothing else can start (%s)" % cur(n2))
        e = snap(n2)
        check(isinstance(e.get("crown"), list) and len(e["crown"]) == 2 and e["crown"][1] > 0.5,
              "the snapshot's crown: [grip, pulse] %s (it flares as it takes hold)" % e.get("crown"))
        check(any(m.get("kind") == "hollow_crown" and m.get("id") == n2.id for m in ws.fx), "the browser hears of it (fx hollow_crown)")
        pos0 = list(n2.pos)
        for i in range(1800):
            s._tick(0.05)
            if n2.d.get("ahold"):
                break
        ah = n2.d.get("ahold") or {}
        check(ah.get("kind") in ("loom", "dynamo") and bool(n2.d.get("crown")) and cur(n2) == "hollow_held",
              "the crown walks her %.0f m to a free %s and it takes her, the crown kept on (%s, after %.0f s)"
              % (math.dist(pos0, n2.pos), ah.get("kind"), cur(n2), i * 0.05))
        # hungry: to the Nutrient Vine
        n3 = woman_at(sp)
        n3.body.hunger, n3.body.thirst = 0.9, 0.75
        HO.crown_on(H, n3, hive, cantor)
        for i in range(10):
            s._tick(0.05)
        task = dict((n3.d.get("crown") or {}).get("task") or {})
        check(task.get("k") == "vine", "hungry and thirsty under the crown: it walks her to the Nutrient Vine (%s)" % task)
        for i in range(2400):
            s._tick(0.05)
            if n3.body.hunger < 0.5 or n3.d.get("ahold"):
                break
        check(n3.body.hunger < 0.5 and n3.body.thirst < 0.5, "she is fed at the vine (hunger %.2f, thirst %.2f after %.0f s)"
              % (n3.body.hunger, n3.body.thirst, i * 0.05))
        ticks(s, 200)
        check(((n3.d.get("crown") or {}).get("task") or {}).get("k") != "vine" or n3.d.get("ahold"),
              "and then on to whatever the hive wants of her (%s)" % ((n3.d.get("crown") or {}).get("task")))
        if n3.d.get("ahold"):
            H.devices.release(n3, "admin")
            ticks(s, 2)
            if not n3.d.get("crown"):
                HO.crown_on(H, n3, hive, cantor)
        for i in range(60):
            if cur(n3) == "crowned":
                break
            s._tick(0.05)
        # her will breaks through, until a pulse
        here = [int(math.floor(n3.pos[0])), int(math.floor(n3.pos[1] + 0.05)), int(math.floor(n3.pos[2]))]
        HO.crown_task(H, n3, {"k": "idle", "at": here}, hold=300.0)      # (the hive parks her here: no seat for now)
        ticks(s, 10)
        ws.fx.clear()
        n3.d["crown"]["will"] = 0.99
        labels = set()
        peak = 0.0
        pulse_tick = None
        for i in range(200):
            s._tick(0.05)
            brc = mgr.brains[n3.id].current
            labels.add(getattr(brc, "label", None))
            pv = n3.d["crown"].get("pulse", 0.0)
            if pv > 0.9 and pulse_tick is None:
                pulse_tick = i
            peak = max(peak, pv)
            if pulse_tick is not None and i - pulse_tick > 45:
                break
        brk = labels & set(HO.BREAK_LABEL.values())
        pulses = [m for m in ws.fx if m.get("kind") == "hollow_pulse" and m.get("id") == n3.id]
        check(bool(brk), "her will outgrows the crown's grip: she breaks through (%s)" % sorted(x for x in labels if x))
        check(bool(pulses) and peak > 0.9 and n3.d["crown"].get("pulse", 1.0) < 0.1 and n3.d["crown"].get("will", 1.0) < 0.5,
              "until a pulse seizes her (fx hollow_pulse; crown[1] %.2f, faded to %.2f; her will knocked back to %.2f)"
              % (peak, n3.d["crown"].get("pulse", 1.0), n3.d["crown"].get("will", 1.0)))
        check(n3.body.parts["head"]["pain"] > 0.05, "the pulse hurts (head pain %.2f)" % n3.body.parts["head"]["pain"])
        # prised off by the player
        p0 = list(p.pos)
        p.pos = [n3.pos[0] + 1.0, n3.pos[1], n3.pos[2]]          # (beside her, to prise it off)
        had = sum(1 for it in p.inv.slots if it and it.get("k") == "thrall_crown")
        txt = HO.free(H, n3, p.id, conn)
        ticks(s, 2)
        sed = max([e_[1] for e_ in n3.body.effects if e_[0] == "sedation"] or [0.0])
        has = sum(1 for it in p.inv.slots if it and it.get("k") == "thrall_crown")
        check(not n3.d.get("crown") and cur(n3) == "disoriented" and sed >= 0.35 and n3.body.parts["head"]["pain"] >= 0.4,
              "prised off: she convulses and is dazed (%s), sedated (%.2f), a headache (%.2f): %r" % (cur(n3), sed, n3.body.parts["head"]["pain"], txt))
        check(has == had + 1 and HK.switch_ok(n3, A.Wander()), "the inert crown goes to the player's pack, and she is her own again")
        p.pos = p0
        check((n3.d.get("taken") or {}).get("stage") == "loose" and "crown" in ((n3.d.get("hollow_scar") or {}).get("kinds") or ()),
              "loose, with the crown's mark on her (%s)" % n3.d.get("hollow_scar"))
        # the hive's power fails: the crowns go slack
        n4 = woman_at(sp)
        HO.crown_on(H, n4, hive, cantor)
        HO.crown_task(H, n4, {"k": "idle", "at": list(start)}, hold=300.0)   # (stood out of the machines for this)
        ticks(s, 30)
        was = hive.get("power", 1.0)
        hive["power"] = 0.0
        for i in range(40):
            s._tick(0.05)
            if not n4.d.get("crown"):
                break
        dazed = cur(n4)
        sed4 = max([e_[1] for e_ in n4.body.effects if e_[0] == "sedation"] or [0.0])
        hive["power"] = was
        check(not n4.d.get("crown") and dazed == "disoriented" and sed4 > 0.2,
              "the hive's power gone: the crown goes slack and she wakes from it, dazed (%s, sedated %.2f)" % (dazed, sed4))
        check(not snap(n4).get("crown"), "and the snapshot has no crown")

        # ============================================================ carried: a ship's beam
        n5 = woman_at(sp)
        base = list(n5.pos)
        n5.d["beam"] = {"ufo": "u_test", "lift": 0.0}
        said = []
        for i in range(80):
            n5.pos = [base[0], base[1] + i * 0.06, base[2]]
            n5.d["beam"]["lift"] = min(1.0, i / 80.0)
            s._tick(0.05)
            if n5.speech and (not said or said[-1] != n5.speech):
                said.append(n5.speech)
        e = snap(n5)
        check((e.get("hold") or {}).get("k") == "beam" and (e.get("hold") or {}).get("m") == "struggle" and bool(said)
              and abs(n5.pos[1] - (base[1] + 79 * 0.06)) < 0.05,
              "lifted in a beam she stays where the beam has her, struggles and cries out (%s)" % said[:2])
        n5.body.effects.append(["sedation", 1.0, 4.0])
        ticks(s, 4)
        check((snap(n5).get("hold") or {}).get("m") == "limp", "and hangs limp once out cold")
        n5.d.pop("beam", None)
        n5.pos = list(base)
        ticks(s, 4)

        # ============================================================ back into the world
        c6 = nav.nearest_standable(w, int(sp[0]) + 2, int(sp[1]), int(sp[2]), 3) or start
        n6 = woman_at([c6[0] + 0.5, c6[1], c6[2] + 0.5])
        h6 = unit("keeper", "reaper", "sentinel", "drone", "wright")
        if h6 is not None:
            h6.pos = [c6[0] + 1.5, n6.pos[1], c6[2] + 0.5]
            HO.tether_on(H, n6, h6.id)
            ticks(s, 10)
            mgr.release(n6.id)
            mgr.release(h6.id)
            back = H.activate(n6.id)
            ticks(s, 10)
            check(back is not None and n6.id in mgr.active and bool(n6.d.get("tether")),
                  "out of the world and back: still on the tether, waiting a moment for its holder")
            H.activate(h6.id)
            ticks(s, 30)
            check(cur(n6) == "tethered", "and led again once her holder is back (%s)" % cur(n6))

        # ============================================================ through a save and reload
        n8 = woman_at(sp)
        HO.crown_on(H, n8, hive, cantor)
        HO.crown_task(H, n8, {"k": "idle", "at": list(start)}, hold=600.0)
        ticks(s, 20)
        keep = {"tethered": n6.id if (h6 is not None and n6.d.get("tether")) else None, "crowned": n8.id}
        ppos = list(p.pos)
        app.unload()
        app.load_world("Holds")
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        H, mgr, w, p = s.hollow, s.npcs, s.world, s.player
        p.body.immortal = True
        p.pos = ppos
        load_chunks(s, p.pos[0], p.pos[2])
        ticks(s, 120)
        if keep["tethered"]:
            nt = mgr.active.get(keep["tethered"])
            check(nt is not None and bool(nt.d.get("tether")) and cur(nt) == "tethered",
                  "after a save and reload she is back on her tether and led (%s)" % (cur(nt) if nt is not None else "not in the world"))
        nc = mgr.active.get(keep["crowned"])
        check(nc is not None and bool(nc.d.get("crown")) and cur(nc) == "crowned",
              "and the crowned one is back under her crown (%s)" % (cur(nc) if nc is not None else "not in the world"))
        # no errors
        mine = [sig for sig in errors._seen if any("holds.py" in str(f[0]) for f in sig[1:] if isinstance(f, tuple))]
        others = [sig for sig in errors._seen if sig not in mine]
        for sig in errors._seen:
            print("     error:", sig, errors._seen[sig].get("total"))
        check(not mine, "no errors in the holds (%d; %d elsewhere)" % (len(mine), len(others)))
        check(not others, "no errors anywhere else either (%d)" % len(others))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            pass
        try:
            writer.flush()
        except Exception:
            pass
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
