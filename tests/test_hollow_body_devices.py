"""The Hollow's four devices that work on the body - the Transport Rack's stasis berth, the Harvest Frame and its Lumen
Gland, the Lithic Cocoon and the Hush Cradle (sentient/hollow/dev_berth.py, dev_frame.py, dev_cocoon.py,
dev_cradle.py) - and the body's bone density (sentient/life/body.py):

  (a) with a real person (an adult woman made by make_npc) in fake hive and device records, her body run by the device
      framework's own held body step (devices.Devices._body):
      * Body.bone: at 1.0 a hit is exactly what it was before the field existed (the old code, copied here, run side by
        side on the same random stream); at 0.6 bones break more often; it is saved, and it comes back by itself;
      * a frame session lowers her blood and raises med.plasma to the Cantor's rotation; the draw slows past 0.2 blood
        loss and never takes her past 0.32; a gem sets for every 250 ml (existing gem items only), drops onto the
        line with its effect, and counts in the hive's stats and lumen; halting stops the draw (and the gland's blood
        runs back); the hive's Wright restarts it;
      * a cocoon takes her bone down to the floor of 0.6 and no further, grows geodes, and crack() gives gems and starts
        over; cut out, ripe geodes fall at its foot;
      * a cradle sedates without knocking anyone out (a frantic woman only for her first 40 s), keeps her alive, and
        makes her recover three times as fast as anywhere else;
      * a berth changes nothing in her body over two game days; its mist thins with the power and she wakes once;
      * one background step of a game day lands where many small ones do (no overshoot), and back in the world her
        body takes what the background did (the frame's draw on the blood clock, the cocoon's bone);
  (b) in a real world with hives (world option "always"): the player goes to a hive, a woman in a frame and one in a
      cocoon are in the world; time runs; her blood falls, gems come down the line (or into a vault), the other's bone
      falls; the panel's halt works through the framework; the world is saved and loaded and the devices' state is
      kept.

    python tests/test_hollow_body_devices.py [seed]          (a few seconds, then about a minute for the world)
"""
import copy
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


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)


# ====================================================================================================== fakes
class _Clock:
    def __init__(self):
        self.t = 1000.0
        self.scale = 1.0


class _App:
    def __init__(self):
        self.sent = []

    def broadcast(self, m):
        self.sent.append(m)


class _Entities:
    def __init__(self):
        self.drops = []

    def drop(self, item, pos, vel=None, owner=None, delay=0.6, thrown_by=None):
        self.drops.append((dict(item), list(pos), owner))


class _NPCs:
    def __init__(self):
        self.index = {}
        self.active = {}

    def _death(self, n, cause):
        n.state = "dead"
        n.body.alive = False
        n.body.cause_of_death = cause


class _Player:
    def __init__(self):
        self.pos = [10000.0, 60.0, 10000.0]
        self.id = "p"


class _S:
    def __init__(self):
        self.clock = _Clock()
        self.npcs = _NPCs()
        self.app = _App()
        self.entities = _Entities()
        self.player = _Player()
        self.sent = []

    def send(self, conn, m):
        self.sent.append(m)


class _Logi:
    def __init__(self):
        self.stored = []
        self.line = []

    def store(self, hive, items):
        self.stored.extend(dict(i) for i in items)

    def drop_on_line(self, hive, item, near):
        self.line.append(dict(item))
        return True


class _Devs:
    def __init__(self, H):
        self.H = H
        self.touched = 0
        self.said = []

    def touch(self, dev, now=False):
        dev["v"] = int(dev.get("v", 1)) + 1
        self.touched += 1

    def log(self, dev, key, tone=0, **params):
        self.said.append((dev["id"], key, tone, params))

    def give_back(self, hive, dev, slot, how="freed", nid=None, n=None):
        from sentient.hollow import devices as D
        nid = nid or dev["occ"][slot]
        return D.KINDS[dev["kind"]].give_back(self.H, hive, dev, slot, nid, n or self.H.s.npcs.active.get(nid)) if nid else 0.0


class FakeH:
    """What the device kinds use of the HollowManager (session.hollow)."""
    def __init__(self, wright=True):
        self.s = _S()
        self.logi = _Logi()
        self.devices = _Devs(self)
        self.logs = []
        self.wright = wright

    def now(self):
        return self.s.clock.t

    def log(self, text, hive=None, kind="hollow"):
        self.logs.append(text)

    def units_of(self, hive, caste=None):
        return ["w1"] if self.wright and caste == "wright" else []

    def deposit(self, hive, items, money=0.0, why="haul"):
        self.logi.store(hive, items)


def woman(seed=3, nid="c1", age=30.0):
    from sentient.life.npc import make_npc, NPC
    d = make_npc(random.Random(seed), nid, None, None, sex="f", age=age)
    n = NPC(d)
    n.d["med"] = {"plasma": 0.0, "bone": 1.0, "hush": 0.0, "strain": 0.0, "hoarse": 0.0, "memgap": [], "mark": True}
    return n


def a_hive(doctrine="harvest"):
    return {"id": "h1", "name": "the test hive", "doctrine": doctrine, "power": 1.0, "lumen": 10, "alarm": 0.0,
            "stats": {"gems": 0, "geodes": 0}, "x": 0, "z": 0}


def a_device(kind, a=(0, 60, 0), did=None):
    from sentient.hollow import devices as D
    dev = {"id": did or "h1:%s:1" % kind, "kind": kind, "a": list(a), "f": 0, "stand": [a[0], a[1], a[2] - 1], "room": "hall",
           "slots": 1, "occ": [None], "cfg": {}, "st": {}, "on": True, "v": 1, "out": 0, "t": 0.0}
    dev["st"] = D.KINDS[kind].st0(dev)
    return dev


def put(H, hive, dev, n, slot=0):
    """What Devices._put does that the kinds see: the hold record, the slot, the index mirror, then on_enter."""
    from sentient.hollow import devices as D
    k = D.KINDS[dev["kind"]]
    now = H.now()
    ah = {"dev": dev["id"], "kind": dev["kind"], "slot": slot, "by": None, "hive": hive["id"], "t": round(now, 1),
          "last": round(now, 1), "how": "keeper", "at": [0, 0, 0], "yaw": 0.0, "m": "enter"}
    n.d["ahold"] = ah
    dev["occ"][slot] = n.id
    H.s.npcs.active[n.id] = n
    H.s.npcs.index[n.id] = {"alive": True, "med": dict(n.d["med"]), "sex": "f", "age": n.age}
    k.on_enter(H, hive, dev, slot, n, ah, now)
    return k, ah


def act(H, hive, dev, v, slot=0, arg=None, by="p", conn=None):
    """A player's verb on the panel v2, as the engine runs it (panel._run, without its monitor and the pack): its table's
    reason when it is not offered, else its effect - the kind's do_, then its lasting effect through the economy.  None
    when done (a loot's Done with its items), or the reason."""
    from sentient.hollow import devices as D
    from sentient.hollow import panel as P
    k = D.KINDS[dev["kind"]]
    C = P.compiled(k)
    vb = C.verbs[v]
    why = P.why_not(P.Ctx(H, hive, dev, k, C, slot, None, by, conn), vb, slot)
    if why is not None:
        return why
    r = getattr(k, vb.do)(H, hive, dev, slot, arg, by, conn)
    if r is False or isinstance(r, str):
        return r or "nothing changes"
    if vb.cls == "sabotage":
        P.apply_effect(H, hive, dev, vb.effect, by)
    return r if isinstance(r, P.Done) else None


def turn(dev, p, v, slot=None):
    """A dial of the panel left at v (its limits are the engine's, tests/test_hollow_controls_fuzz.py)."""
    from sentient.hollow import devices as D
    from sentient.hollow import panel as P
    P._dial_set(dev, P.compiled(D.KINDS[dev["kind"]]).dials[p], slot, v)


class _Self:
    def __init__(self, s):
        self.s = s


def held(H, hive, dev, n, ah, secs, slot=0, each=None):
    """`secs` real seconds of the framework's held update: the body ten times a second (devices.Devices._body, the hive's
    air, fed), the kind's tick once a second, the index mirror copied, the device at work.  Returns [(t, event)]."""
    from sentient.hollow import devices as D
    k = D.KINDS[dev["kind"]]
    fs = _Self(H.s)
    rt = {"ev": []}
    out = []
    sc = H.s.clock.scale
    for i in range(int(secs)):
        for _ in range(10):
            H.s.clock.t += sc / 10.0
            D.Devices._body(fs, n, k, hive, dev, ah, rt, 0.1, H.s.clock.t)
            if not n.alive:
                return out
        for e in k.tick(H, hive, dev, slot, n, ah, sc, H.s.clock.t) or []:
            out.append((H.s.clock.t, e))
        H.s.npcs.index[n.id]["med"] = dict(n.d.get("med") or {})
        ah["last"] = round(H.s.clock.t, 1)
        if k.work(H, hive, dev, sc, H.s.clock.t):
            H.devices.touch(dev)
        if each is not None:
            each(i)
    return out


# ====================================================================================================== the old hit
_OLD_MULT = {"blunt": 1.0, "cut": 1.0, "pierce": 1.1, "firearm": 1.35, "fall": 1.0, "burn": 0.8, "bite": 1.0}


def old_hit(self, part=None, dmg=10.0, dtype="blunt", source=None, rng=None, armor=0.0):
    """Body.hit as it was before the bone field (copied verbatim but for the module's names)."""
    from sentient.life.body import PARTS, HIT_WEIGHTS, ORGANS, BONES
    rng = rng or random
    if not self.alive:
        return []
    if self.god:
        self.sense(part or "chest", "impact", min(1.0, dmg / 30.0), source)
        return ["shrug"]
    if part is None:
        r = rng.random() * sum(HIT_WEIGHTS.values())
        for k, w in HIT_WEIGHTS.items():
            r -= w
            if r <= 0:
                part = k
                break
        part = part or "chest"
    p = self.parts[part]
    mult = _OLD_MULT.get(dtype, 1.0)
    dmg = max(0.0, dmg * mult * (1 - armor))
    p["hp"] = max(0.0, p["hp"] - dmg)
    ev = []
    frac = PARTS[part]
    if dtype in ("cut", "pierce", "firearm", "bite"):
        bleed = dmg * frac[1] * {"cut": 1.3, "pierce": 1.0, "firearm": 1.6, "bite": 0.9}[dtype] * 0.9
        p["bleed"] += bleed
        p["dressed"] = False
        ev.append("bleeding")
    if dtype in ("blunt", "fall") and BONES.get(part) and dmg > p["max"] * 0.35 and rng.random() < 0.55:
        if not p["frac"]:
            p["frac"] = True
            ev.append("fracture:" + BONES[part])
    if dtype == "burn":
        p["burn"] = min(1.0, p["burn"] + dmg / p["max"])
    organs = ORGANS.get(part, [])
    if organs and rng.random() < frac[2] * min(1.0, dmg / 15.0) * (1.6 if dtype in ("pierce", "firearm") else 0.7):
        o = rng.choice(organs)
        self.organs[o] = max(0.0, self.organs[o] - min(1.0, dmg / 40.0))
        ev.append("organ:" + o)
        if o in ("carotid",):
            p["bleed"] += 25.0
        if o == "lungs":
            self.spo2 -= 6
    p["pain"] = min(1.0, p["pain"] + dmg / p["max"] * 0.9 + (0.3 if p["frac"] else 0))
    self.adrenaline = min(1.0, self.adrenaline + 0.25)
    self.sense(part, "pain", min(1.0, dmg / 20.0), source, {"dtype": dtype})
    if part == "head" and dmg > 12 and rng.random() < 0.45 and not self.immortal:
        self.consciousness = min(self.consciousness, 0.25)
        ev.append("knockout")
    if self.immortal:
        self._immortal_floor()
    self._check_death()
    if not self.alive:
        ev.append("death")
    return ev


# ====================================================================================================== (a) units
def t_load():
    import subprocess
    print("-- the kinds load, whichever module is imported first")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for m in ("dev_cradle", "dev_frame", "dev_cocoon", "dev_berth", "devices"):
        code = ("import sys; sys.path.insert(0, %r)\nimport sentient.hollow.%s\nfrom sentient.hollow import devices as D\n"
                "print(sorted((k, type(D.KINDS[k]).__module__.rsplit('.', 1)[-1]) for k in ('berth', 'cocoon', 'cradle', 'frame')))"
                % (ROOT, m))
        r = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env, timeout=120)
        want = "[('berth', 'dev_berth'), ('cocoon', 'dev_cocoon'), ('cradle', 'dev_cradle'), ('frame', 'dev_frame')]"
        check(r.stdout.strip().endswith(want) and "Error" not in r.stderr, "%s imported first: all four kinds registered%s"
              % (m, "" if r.stdout.strip().endswith(want) else " - " + (r.stdout + r.stderr)[-300:]))


def t_bone():
    from sentient.life.body import Body, PARTS
    print("-- Body.bone")
    b = Body(60, 1.65, 0.5, "f", 30)
    check(b.bone == 1.0 and b.to_json().get("bone") == 1.0, "a new body's bone is sound (1.0) and saved")
    same = 0
    total = 0
    parts = list(PARTS.keys())
    for seed in range(400):
        r0 = random.Random(seed)
        b1 = Body(r0.uniform(45, 90), 1.7, r0.random(), "f", 30)
        if seed % 7 == 0:
            b1.immortal = True
        b2 = copy.deepcopy(b1)
        ok = True
        for j in range(12):
            part = r0.choice(parts + [None, None])
            dmg = r0.uniform(0, 45)
            dtype = r0.choice(("blunt", "fall", "cut", "pierce", "firearm", "burn", "bite", "blunt", "fall"))
            armor = r0.choice((0.0, 0.0, 0.3))
            ra, rb = random.Random(seed * 100 + j), random.Random(seed * 100 + j)
            e1 = b1.hit(part, dmg, dtype, None, ra, armor)
            e2 = old_hit(b2, part, dmg, dtype, None, rb, armor)
            total += 1
            if e1 != e2 or ra.getstate() != rb.getstate():
                ok = False
        j1, j2 = b1.to_json(), b2.to_json()
        j1.pop("bone", None)
        j2.pop("bone", None)
        if ok and j1 == j2 and b1.sensations == b2.sensations:
            same += 1
    check(same == 400, "at bone 1.0 every hit is exactly what the old code did: events, body, random stream (%d/400 bodies, %d hits)"
          % (same, total))

    def fractures(bone, n=4000):
        rng = random.Random(42)
        got = 0
        for _ in range(n):
            bb = Body(60, 1.65, 0.5, "f", 30)
            bb.bone = bone
            if any(e.startswith("fracture") for e in bb.hit("l_shin", rng.uniform(5, 20), "fall", None, rng)):
                got += 1
        return got / float(n)
    f1, f8, f6 = fractures(1.0), fractures(0.8), fractures(0.6)
    check(f6 > f8 > f1 * 1.2 and f1 > 0.05, "a lower bone breaks more easily (falls on the shin: %.2f at 1.0, %.2f at 0.8, %.2f at 0.6)"
          % (f1, f8, f6))
    bb = Body(60, 1.65, 0.5, "f", 30)
    bb.bone = 0.6
    b2 = Body.from_json(bb.to_json())
    check(abs(b2.bone - 0.6) < 1e-9, "the bone density survives to_json / from_json")
    for _ in range(240):
        b2.tick(5.0, {"temp_c": 20.0, "sheltered": True, "warmth": 1.0, "exertion": 0.08})
    check(abs(b2.bone - (0.6 + 0.05)) < 0.004, "it comes back by itself at about 0.05 a game day (%.4f after a day)" % b2.bone)
    b3 = Body(60, 1.65, 0.5, "f", 30)
    for _ in range(100):
        b3.tick(5.0, {"temp_c": 20.0})
    check(b3.bone == 1.0, "a sound bone stays exactly 1.0 through the ticks")
    b4 = Body(60, 1.65, 0.5, "f", 30)
    b4.bone = "junk"
    check(b4.bone_density() == 1.0 and b4.hit("l_shin", 5.0, "fall", None, random.Random(1)) is not None,
          "a nonsense value reads as sound bone (no error)")


def t_frame():
    from sentient.items import items as I
    from sentient.hollow import devices as D
    from sentient.hollow import dev_frame as FR
    print("-- the Harvest Frame")
    random.seed(11)
    H = FakeH()
    H.s.player.pos = [3.0, 60.0, 3.0]                  # near enough to see the gems drop
    hive = a_hive("harvest")
    dev = a_device("frame")
    n = woman(3)
    b = n.body
    blood0 = b.blood
    k, ah = put(H, hive, dev, n)
    t0_clock = H.now()
    check(type(k).__module__.endswith("dev_frame") and dev["st"].get("on") is True, "the frame kind is registered and set going")
    peak = [0.0, 1.0]
    plasma_at_done = []

    def each(i):
        peak[0] = max(peak[0], b.blood_loss)
        if dev["proc"].get("done") and not plasma_at_done:
            plasma_at_done.append(n.d["med"]["plasma"])
    t0 = time.time()
    evs = held(H, hive, dev, n, ah, 220, each=each)
    ms = (time.time() - t0) * 1000.0 / 220
    ml = dev["proc"]["ml"]
    gems = list(H.logi.line)
    check(peak[0] > 0.15 and b.blood < blood0, "the draw lowers her blood (peak loss %.3f)" % peak[0])
    check(dev["proc"].get("done") and 700 <= ml <= 800.5, "a session draws up to 800 ml and ends (%.0f ml)" % ml)
    pd = plasma_at_done[0] if plasma_at_done else 0.0
    check(0.5 <= pd <= 0.6, "it raises med.plasma to the Cantor's rotation (%.3f at the session's end)" % pd)
    check(len(gems) == int(ml // 250) and abs(dev["st"]["gem"] - (ml / 250.0 - len(gems))) < 0.02,
          "a gem for every 250 ml: %d gems for %.0f ml, the next %.2f grown" % (len(gems), ml, dev["st"]["gem"]))
    check(gems and all(g["k"] in I.ITEMS and g["k"].startswith("gem_") for g in gems), "only existing gem items: %s" % [g["k"] for g in gems])
    check(hive["stats"]["gems"] == len(gems) and hive["lumen"] == 10 + len(gems), "the hive counts them (stats %s, lumen %d)"
          % (hive["stats"]["gems"], hive["lumen"]))
    fxs = [m for m in H.s.app.sent if m.get("kind") == "hollow_gem"]
    check(len(fxs) == len(gems) and all(m.get("k") in I.ITEMS and len(m.get("pos") or ()) == 3 for m in fxs),
          "each gem drops with its effect (hollow_gem with pos and k)")
    words = [e for _, e in evs]
    check(words.count("gem") == len(gems) and "dizzy" in words, "her mind hears of it: %s" % sorted(set(words)))
    check(dev["proc"]["fill"] == 0 and b.blood_loss < peak[0] - 0.05, "the gland's blood runs back when the session ends")
    sp = k.snap(H, dev, 0, n, ah)
    v = k.vals(H, hive, dev, 0, n, H.s.npcs.index[n.id])
    check(set(sp) == {"flow", "gem"} and v["draw"] == 0.0 and not v["halted"] and v["fill"] == 0 and v["made"] == len(gems),
          "snap %s, the panel's values %s" % (sp, v))
    said = [e[1] for e in H.devices.said]
    check(said.count("gem") == len(gems) and said.count("over") == 1, "the hive's log tells of it: %s" % said)
    check(n.d["med"].get("draw_t", 0) >= t0_clock + 60 and n.d["med"]["draw_t"] < H.now(),
          "med.draw_t is the last second she was drawn (audit D6: the hive's daily draw budget)")
    print("     a session: %.0f ml in %.0f clock s, %.2f ms per held second" % (ml, 220, ms))

    # the stop: put back on the frame long before her blood has come back
    H2 = FakeH()
    hive2 = a_hive("harvest")
    dev2 = a_device("frame")
    n2 = woman(23, "c2")
    n2.body.blood = n2.body.blood_max * (1.0 - 0.27)
    k2, ah2 = put(H2, hive2, dev2, n2)
    mx = [0.0]
    flows = []

    def each2(i):
        mx[0] = max(mx[0], n2.body.blood_loss)
        flows.append((n2.body.blood_loss, dev2["st"]["flow"]))
    evs2 = held(H2, hive2, dev2, n2, ah2, 600, each=each2)
    slow = [f for l, f in flows if l > 0.22 and f > 0]
    check(mx[0] <= FR.STOP_LOSS + 1e-6 and n2.alive, "the draw never takes her past %.2f blood loss (peak %.4f, alive)" % (FR.STOP_LOSS, mx[0]))
    check(slow and max(slow) < 0.8, "past 0.2 blood loss the draw slows (flow %.2f at most, 1.0 at full speed)" % max(slow or [9]))
    w2 = [e for _, e in evs2]
    check("dizzy" in w2 and "cold" in w2, "dizzy and cold, low on blood: %s" % sorted(set(w2)))

    # the panel's levers: the pumps eased, halted, the gland rinsed, starved; the hive's Wright starts it again
    H3 = FakeH()
    hive3 = a_hive("labor")
    dev3 = a_device("frame")
    n3 = woman(7, "c3")
    k3, ah3 = put(H3, hive3, dev3, n3)
    p3 = dev3["proc"]
    held(H3, hive3, dev3, n3, ah3, 40)
    ml0 = p3["ml"]
    e1 = k3.exposure(H3, hive3, dev3, 0, n3, {})["draw_ml"]
    turn(dev3, "pumps", 0.3)
    e2 = k3.exposure(H3, hive3, dev3, 0, n3, {})["draw_ml"]
    held(H3, hive3, dev3, n3, ah3, 20)
    v = k3.vals(H3, hive3, dev3, 0, n3, {})
    check(abs(p3["ml"] - ml0 - 0.3 * FR.RATE * 20) < 1.0 and e2 < 0.4 * e1 and v["draw"] == 75.0 and v["rate"] == 250.0,
          "the pumps eased to 0.3: %.0f ml in 20 clock s for %.0f (75 ml a game hour of the hive's 250), and she is to lose %.0f "
          "ml in the hour ahead, not %.0f" % (p3["ml"] - ml0, FR.RATE * 20, e2, e1))
    check(k3.session_s(H3, hive3, dev3, 0, None) == 160.0 and abs(k.session_s(H, hive, dev, 0, None) - 800 / 6.0) < 1e-6,
          "her session on the clock is the hive's 800 ml at the hive's rate, whatever the pumps' setting")
    turn(dev3, "pumps", 1.0)
    held(H3, hive3, dev3, n3, ah3, 30)
    ml0, fill0, loss0 = p3["ml"], p3["fill"], n3.body.blood_loss
    check(act(H3, hive3, dev3, "rinse") == "Halt the draw first." and act(H3, hive3, dev3, "free") == "Halt the draw first."
          and act(H3, hive3, dev3, "choke") == "Halt and rinse first.", "while it draws: neither rinsed, unclamped nor starved")
    check(act(H3, hive3, dev3, "halt") is None and dev3["st"]["on"] is False, "halt: the draw stops (st.on False)")
    check(act(H3, hive3, dev3, "halt") == "The draw is stopped." and act(H3, hive3, dev3, "free") == "Rinse the gland back first.",
          "halted once; the clamps wait for the gland")
    held(H3, hive3, dev3, n3, ah3, 6)
    slow = fill0 - p3["fill"]
    check(act(H3, hive3, dev3, "rinse") is None and k3.vals(H3, hive3, dev3, 0, n3, {})["rinsing"] and k3.lamp(H3, hive3, dev3) == "rinsing",
          "rinsed: the lamp says so")
    held(H3, hive3, dev3, n3, ah3, 6)
    fast = fill0 - slow - p3["fill"]
    check(abs(slow - 70) < 1 and abs(fast - 140) < 1, "the gland gives back by itself (%.0f ml in 6 clock s), rinsed twice as fast "
          "(%.0f)" % (slow, fast))
    held(H3, hive3, dev3, n3, ah3, 12)
    check(fill0 == 350 and p3["fill"] == 0 and n3.body.blood_loss < loss0 - 0.05 and act(H3, hive3, dev3, "rinse") == "The gland is empty.",
          "the gland's blood runs back into her, all of it")
    held(H3, hive3, dev3, n3, ah3, 90)
    check(p3["ml"] == ml0 and dev3["st"]["flow"] == 0.0, "no more is drawn while halted (%.0f ml)" % p3["ml"])
    check(not k3.restart(H3, hive3, dev3, "p") and k3.restart(H3, hive3, dev3, "w1") and dev3["st"]["on"] is True
          and "stopped" not in p3, "the hive's Wright restarts it, never the player")
    held(H3, hive3, dev3, n3, ah3, 20)
    check(p3["ml"] > ml0, "and the draw goes on")
    # unseen, the hive's Wright comes round by itself
    act(H3, hive3, dev3, "halt")
    H3.s.clock.t += FR.HALT_WAIT + 1
    k3.work(H3, hive3, dev3, 1.0, H3.s.clock.t)
    check(dev3["st"]["on"] is True, "far from the player a halted frame is started again after %d game hours" % (FR.HALT_WAIT / 50))
    # starved: no gem sets and nobody is drawn - not even a woman clamped in after - until a Wright clears it
    H4 = FakeH()
    hive4 = a_hive("labor")
    dev4 = a_device("frame")
    dev4["st"].update({"gem": 0.62, "gk": "gem_ruby"})
    k4 = D.KINDS["frame"]
    got = act(H4, hive4, dev4, "gem", None)
    check([dict(i) for i in got.items] == [{"k": "gem_ruby", "n": 1}] and dev4["st"]["gem"] == 0 and dev4["st"]["gk"] is None
          and act(H4, hive4, dev4, "gem", None) == "Nothing to prise.", "the half-grown gem prised out: the stone it was setting, "
          "once; under half grown there is nothing to prise")
    check(act(H4, hive4, dev4, "choke", None) is None and k4.lamp(H4, hive4, dev4) == "starved" and dev4["st"]["on"] is False
          and act(H4, hive4, dev4, "choke", None) == "It is starved already.", "an empty frame starved")
    n4 = woman(9, "c4")
    put(H4, hive4, dev4, n4)
    held(H4, hive4, dev4, n4, n4.d["ahold"], 60)
    check(dev4["proc"]["ml"] == 0 and dev4["proc"]["fill"] == 0 and n4.body.blood_loss < 1e-9 and dev4["st"]["gem"] == 0,
          "a woman clamped into a starved frame is not drawn")
    check(k4.restart(H4, hive4, dev4, "w1") and not dev4["proc"].get("starved"), "a Wright clears it")
    held(H4, hive4, dev4, n4, n4.d["ahold"], 30)
    check(dev4["proc"]["ml"] > 100, "and it draws again (%.0f ml)" % dev4["proc"]["ml"])
    # the RX rule: every way out gives her the gland's blood first; her body no worse
    fill, blood = dev4["proc"]["fill"], n4.body.blood
    k4.emergency(H4, hive4, dev4, 0)
    check(fill > 100 and abs(n4.body.blood - blood - fill) < 0.01 and dev4["proc"]["fill"] == 0 and dev4["st"]["on"] is False
          and k4.give_back(H4, hive4, dev4, 0, n4.id, n4) == 0.0, "the clamps sprung: stopped, the gland's %.0f ml back in her, once" % fill)
    q = [FR.pick_gem(random.Random(i), 0.5) for i in range(3000)]
    share = {g: q.count(g) / 3000.0 for g in set(q)}
    check(share.get("gem_quartz", 0) > 0.35 and 0.005 < share.get("gem_diamond", 0) < 0.05 and all(g in I.ITEMS for g in share),
          "quartz commonly (%.2f), diamond rarely (%.3f)" % (share.get("gem_quartz", 0), share.get("gem_diamond", 0)))


def t_cocoon():
    from sentient.items import items as I
    from sentient.hollow import dev_cocoon as CO
    from sentient.hollow import devices as D
    print("-- the Lithic Cocoon")
    random.seed(12)
    H = FakeH()
    H.s.player.pos = [2.0, 60.0, 2.0]
    H.s.clock.scale = 20.0
    hive = a_hive()
    dev = a_device("cocoon")
    n = woman(3)
    b = n.body
    k, ah = put(H, hive, dev, n)
    lows = [1.0]

    def each(i):
        lows[0] = min(lows[0], b.bone)
    held(H, hive, dev, n, ah, int(2 * 1200 / 20), each=each)
    med = n.d["med"]
    check(abs(b.bone - 0.6) < 1e-9 and lows[0] >= 0.6 - 1e-9 and abs(med["bone"] - b.bone) < 1e-6,
          "two game days take her bone down to the floor of 0.6 and no further (body %.3f, med %.3f)" % (b.bone, med["bone"]))
    check(b.nausea >= 0.3 and n.alive, "the leached calcium sickens her (nausea %.2f), but she lives" % b.nausea)
    g = dev["st"]["grow"]
    check(0.5 <= g < 1.0 and dev["st"]["cr"] == min(9, int(g * 10)), "the geodes grow (grow %.3f, %d crystals)" % (g, dev["st"]["cr"]))
    items = k.crack(H, hive, dev, by="w1")
    check(items and all(it["k"] in I.ITEMS and it["k"] in ("gem_emerald", "gem_sapphire", "gem_ruby", "gem_diamond") for it in items),
          "crack() gives large gems: %s" % items)
    check(H.logi.stored == items and dev["st"]["grow"] == 0 and dev["st"]["cr"] == 0, "into the vault; the shell starts over")
    check(hive["stats"]["geodes"] == sum(it["n"] for it in items), "the hive counts them (%d)" % hive["stats"]["geodes"])
    check(any(m.get("kind") == "hollow_crack" for m in H.s.app.sent), "with its effect (hollow_crack)")
    evs = held(H, hive, dev, n, ah, 1)
    check([e for _, e in evs] == ["crack"], "she hears it at her next tick")
    check(k.crack(H, hive, dev) == [], "nothing ripe: nothing to crack")
    full = CO.geodes({"id": "x", "out": 0}, 1.0)
    half = CO.geodes({"id": "x", "out": 0}, 0.5)
    check(sum(i["n"] for i in full) == 4 and sum(i["n"] for i in half) == 1, "more the more grown (%d at full, %d at half)"
          % (sum(i["n"] for i in full), sum(i["n"] for i in half)))
    # cut out with ripe geodes: they fall at its foot
    dev["st"]["grow"] = 0.8
    k.on_free(H, hive, dev, 0, n.id, n, "p", "freed")
    drops = H.s.entities.drops
    st = dev["stand"]
    check(drops and all(abs(p[0] - (st[0] + 0.5)) < 0.01 and abs(p[2] - (st[2] + 0.5)) < 0.01 for _, p, _o in drops)
          and dev["st"]["grow"] == 0, "cut out, the ripe geodes fall at its stand (%d gems)" % len(drops))
    sp = k.snap(H, dev, 0, n, ah)
    vit = k.vals(H, hive, dev, 0, None, {"med": {"bone": 0.7}})
    check(set(sp) == {"grow", "cr"} and vit["bone"] == 0.7 and vit["eta"] == "now", "snap %s; out of the world the panel "
          "reads her record (bone %.2f)" % (sp, vit["bone"]))
    # the panel: the leach slowed - her bones and the geodes alike -, water, the bands scored and cut, the shell soured
    from sentient.hollow import panel as P
    C = P.compiled(k)
    lost, grown, eta = {}, {}, {}
    for dial in (1.0, 0.3):
        H5, hv5, d5, n5 = FakeH(), a_hive(), a_device("cocoon"), woman(31, "c5")
        H5.s.clock.scale = 10.0
        k5, ah5 = put(H5, hv5, d5, n5)
        turn(d5, "leach", dial)
        exp0 = P.exposure(H5, hv5, d5, 0, k5)
        for _ in range(6):
            held(H5, hv5, d5, n5, ah5, 5)                    # (an hour of hers at a time: six in all)
            k5.work(H5, hv5, d5, 50.0, H5.now())
        lost[dial], grown[dial] = 1.0 - n5.body.bone, d5["st"]["grow"]
        v5 = k5.vals(H5, hv5, d5, 0, n5, {})
        eta[dial] = (v5["lost"], v5["per_day"], v5["eta"], round(exp0["bone"], 4), round(v5["bone"], 2))
    check(abs(lost[1.0] - 0.18) < 0.02 and abs(lost[0.3] - 0.3 * lost[1.0]) < 0.01 and abs(grown[0.3] - 0.3 * grown[1.0]) < 0.01
          and eta[1.0][3] == 0.03 and eta[0.3][3] == 0.009, "the leach at 0.3: her bone %.3f instead of %.3f in six hours, the "
          "geodes %.3f instead of %.3f (%s; %s)" % (lost[0.3], lost[1.0], grown[0.3], grown[1.0], eta[0.3], eta[1.0]))
    n5.body.thirst = 0.5
    drank = act(H5, hv5, d5, "water")
    check(drank is None and abs(n5.body.thirst - 0.2) < 1e-9 and C.verbs["water"].cd == 1200.0, "water: her thirst eased")
    early = act(H5, hv5, d5, "free"), act(H5, hv5, d5, "sour", None), act(H5, hv5, d5, "geode", None)
    st0 = P.seq_states(C.seqs["out"], P.Ctx(H5, hv5, d5, k5, C, 0, None, "p", None).v)
    scored = act(H5, hv5, d5, "score"), act(H5, hv5, d5, "score")
    st1 = P.seq_states(C.seqs["out"], P.Ctx(H5, hv5, d5, k5, C, 0, None, "p", None).v)
    open_ = P.why_not(P.Ctx(H5, hv5, d5, k5, C, 0, None, "p", None), C.verbs["free"], 0)
    check(early == ("Score the bands first.", "Only with nobody in it.", "Nothing is ripe.") and scored == (None, "They are scored through.")
          and [x[0] for x in st0] == ["ready", "locked"] and [x[0] for x in st1] == ["done", "ready"] and open_ is None
          and C.verbs["score"].hold == 2.0 and C.verbs["free"].hold == 3.0,
          "the way out: score the bands (2 s), cut them through (3 s): %s -> %s" % ([x[0] for x in st0], [x[0] for x in st1]))
    held(H5, hv5, d5, n5, ah5, 6)
    check(k5.vals(H5, hv5, d5, 0, n5, {})["bands"] == "whole", "left at that, the resin runs back into the cuts within the hour")
    d5["st"]["grow"] = 0.97
    got = act(H5, hv5, d5, "geode", None)
    evs5 = held(H5, hv5, d5, n5, ah5, 1)
    check(isinstance(got, P.Done) and len(got.items) == 1 and got.items[0]["n"] == 1 and got.items[0]["k"].startswith("gem_")
          and abs(d5["st"]["grow"] - 0.72) < 0.01 and "crack" in [e for _, e in evs5], "a ripe geode broken off: %s, a quarter of the "
          "growth with it (%.2f left); she hears it at her back" % (got.items, d5["st"]["grow"]))
    d5["occ"][0] = None
    d5["st"]["grow"] = 0.2
    k5.on_free(H5, hv5, d5, 0, n5.id, n5, "p", "freed")
    sour = act(H5, hv5, d5, "sour", None)
    k6, ah6 = put(H5, hv5, d5, n5)                           # (a hive that puts her back all the same: a soured shell draws nothing)
    bone0, g0 = n5.body.bone, d5["st"]["grow"]
    held(H5, hv5, d5, n5, ah6, 10)
    k5.work(H5, hv5, d5, 100.0, H5.now())
    check(sour is None and d5["st"]["on"] is False and n5.body.bone >= bone0 and d5["st"]["grow"] == g0
          and P.exposure(H5, hv5, d5, 0, k5)["bone"] == 0.0 and k5.lamp(H5, hv5, d5) == "soured",
          "soured: it draws nothing of her and grows nothing (bone %.3f, growth %.2f)" % (n5.body.bone, g0))
    d5["occ"][0] = None
    H5.s.clock.t += 151.0
    H5.s.player.pos = [500.0, 60.0, 500.0]
    k5.work(H5, hv5, d5, 1.0, H5.now())
    check(not k5.soured(d5) and [x[1] for x in H5.devices.said] == ["water", "scored", "prised", "soured", "poured"],
          "far from the player a Wright pours it again after three game hours (the log: %s)" % [x[1] for x in H5.devices.said])
    check(k.needs_power is False and k.free_label == "Cut her out" and k.free_s == 8.0, "the resin holds without power; 'Cut her out' (8 s)")
    # ... so on a dark deck past the care reserve, where the care and comfort kinds let their women go to warmth
    # (economy.let_out_cold; test_hollow_econz.py Z6 and Z9), she stays until the dark decks' pass finds her a lit place: and
    # here is why she may.  Three game days with no power at all, put in already chilled, hungry and dry, beside her twin on a
    # deck at full power: the resin keeps her core in its band, she is fed, her blood is whole, her bones stop at the floor,
    # and nothing of her comes out worse than her twin's: what the hours take of her there, the dark adds nothing to
    lo7, hi7 = D.temp_band("cocoon", 2)

    def three_days(power):
        H7, hv7, d7, n7 = FakeH(), a_hive(), a_device("cocoon"), woman(33, "c7")
        random.seed(77)
        H7.s.clock.scale = 20.0
        hv7["power"] = power
        b7 = n7.body
        b7.temp, b7.hunger, b7.thirst, b7.bone = 35.2, 0.7, 0.7, 0.7
        k7, ah7 = put(H7, hv7, d7, n7)
        seen = []
        held(H7, hv7, d7, n7, ah7, int(3 * 1200 / 20),
             each=lambda i: seen.append((b7.temp, max(b7.hunger, b7.thirst), b7.bone, b7.blood_loss)))
        return n7, [f(x) for x, f in zip(zip(*seen), (min, max, min, max))], max(x[0] for x in seen)
    lit, dark = three_days(1.0), three_days(0.0)
    worse = D.body_worse(D.body_mark(lit[0].body), dark[0].body)
    (cold, need, bone, loss), warm = dark[1], dark[2]
    check(dark[0].alive and lo7 >= 35.9 and cold >= lo7 - 1e-9 and warm <= hi7 + 1e-9 and need <= D.FED_MAX + 0.03 * 20.0 / 50.0 + 1e-9  # (a second's leach over)
          and bone >= 0.6 - 1e-9 and loss <= 0.01 and not worse,
          "three game days with no power: her core %.2f-%.2f C, hunger and thirst never over %.2f, bone %.2f (the floor), blood lost "
          "%.3f, nothing worse than her twin's at full power (%s) - the shell's own warmth and feeding need no deck"
          % (cold, warm, need, bone, loss, worse))


def t_cradle():
    from sentient.hollow import dev_cradle as CR
    print("-- the Hush Cradle")
    random.seed(13)
    H = FakeH()
    hive = a_hive()
    dev = a_device("cradle")
    n = woman(5)
    b = n.body
    k, ah = put(H, hive, dev, n)
    cs = []
    held(H, hive, dev, n, ah, 60, each=lambda i: cs.append(b.consciousness))
    check(all(c >= 0.25 for c in cs) and abs(cs[-1] - 0.44) < 0.03 and b.sedation == 0.7,
          "the vapour sedates without knocking her out (consciousness %.2f, never below %.2f)" % (cs[-1], min(cs)))
    # a frantic one is put out for her first breaths of it
    H2 = FakeH()
    dev2 = a_device("cradle")
    n2 = woman(9, "c2")
    n2.mind.emotions["fear"] = 0.9
    k2, ah2 = put(H2, hive, dev2, n2)
    cs2 = []
    evs2 = held(H2, hive, dev2, n2, ah2, 70, each=lambda i: cs2.append(n2.body.consciousness))
    check(cs2[20] < 0.25 and cs2[60] > 0.4 and [e for _, e in evs2] == ["wake"],
          "a frantic woman is out cold for her first 40 s, then drowsy (%.2f, %.2f; %s)" % (cs2[20], cs2[60], [e for _, e in evs2]))
    # recovery, a game day at scale 10
    H3 = FakeH()
    H3.s.clock.scale = 10.0
    dev3 = a_device("cradle")
    n3 = woman(7, "c3")
    b3 = n3.body
    n3.d["med"].update({"plasma": 0.55, "bone": 0.72, "strain": 0.6, "hoarse": 0.6, "hush": 0.0})
    b3.bone = 0.72
    b3.blood = b3.blood_max * 0.8
    b3.energy = 0.2
    b3.parts["l_forearm"]["hp"] = 10.0
    k3, ah3 = put(H3, hive, dev3, n3)
    held(H3, hive, dev3, n3, ah3, 60)                        # 12 game hours
    m = n3.d["med"]
    check(abs(m["plasma"] - (0.55 - 0.75 / 2)) < 0.02 and abs(m["strain"] - (0.6 - 0.3)) < 0.02 and abs(m["hoarse"] - 0.3) < 0.02,
          "in half a game day plasma, strain and hoarseness fall at three times the outside rate (%.3f %.3f %.3f)"
          % (m["plasma"], m["strain"], m["hoarse"]))
    check(abs(m["hush"] - 0.48) < 0.02, "the hush builds 0.04 an hour (%.3f after 12 h)" % m["hush"])
    check(b3.energy > 0.75 and b3.blood_loss < 0.01 and b3.parts["l_forearm"]["hp"] > 25 and b3.bone > 0.85,
          "energy %.2f, blood loss %.3f, the forearm %.1f/30, bone %.3f" % (b3.energy, b3.blood_loss, b3.parts["l_forearm"]["hp"], b3.bone))
    held(H3, hive, dev3, n3, ah3, 120)                       # a whole game day more
    check(n3.alive and n3.body.consciousness >= 0.25, "a long stay keeps her alive and drowsy (consciousness %.2f)" % n3.body.consciousness)
    k3.on_free(H3, hive, dev3, 0, n3.id, n3, "p", "freed")
    sed = [e for e in n3.body.effects if e[0] == "sedation"]
    check(len(sed) == 1 and sed[0][1] == 0.5 and 60 <= sed[0][2] <= 120, "cut down, she comes out groggy (%s)" % sed)
    # ... never groggier than she was: set down at once, before the mist reached her, she walks away clear-headed; with
    # hardly any left in her, no more than that
    from sentient.hollow import devices as D
    for left, want in ((None, 0.0), (0.0, 0.0), (0.2, 0.2), (0.7, 0.5)):
        H5 = FakeH()
        dev5 = a_device("cradle")
        n5 = woman(19, "c5")
        k5, ah5 = put(H5, hive, dev5, n5)
        n5.body.effects = [e for e in n5.body.effects if e[0] != "sedation"]
        if left is not None:
            n5.body.effects.append(["sedation", left or 0.7, 20.0 if left else 0.0])      # (0: a breath of it just worn off)
        m5 = D.body_mark(n5.body)
        k5.on_free(H5, hive, dev5, 0, n5.id, n5, "p", "freed")
        got = max([e[1] for e in n5.body.effects if e[0] == "sedation" and e[2] > 0] or [0.0])
        check(abs(got - want) < 1e-6 and not D.body_worse(m5, n5.body),
              "set down with %s of the mist in her she has %.1f of it, no worse in anything (%s)" % (
                  "none" if left is None else left, got, D.body_worse(m5, n5.body)))
    # the vapour purged: clean air for the rest of her stay - she clears within half a minute, gains no hush, mends at half
    from sentient.hollow import panel as P
    H4 = FakeH()
    dev4 = a_device("cradle")
    n4 = woman(17, "c4")
    n4.d["med"].update({"plasma": 0.5, "strain": 0.5, "hoarse": 0.5, "hush": 0.2, "bone": 0.8})
    n4.body.bone = 0.8
    n4.mind.emotions["fear"] = 0.9                           # (frantic: out cold at first)
    k4, ah4 = put(H4, hive, dev4, n4)
    held(H4, hive, dev4, n4, ah4, 20)
    was = (n4.body.consciousness, P.exposure(H4, hive, dev4, 0, k4))
    v4 = k4.vals(H4, hive, dev4, 0, n4, {})
    check(v4["r_plasma"] == "0.49, 0.37 too much" and v4["r_hush"].endswith("of 0.35") and v4["eta"].startswith("in about 11 h")
          and v4["vapour"] == "on" and v4["mends"].startswith("three times"),
          "the panel: when she is moved on (plasma %s; hush %s; all of it %s)" % (v4["r_plasma"], v4["r_hush"], v4["eta"]))
    C4 = P.compiled(k4)
    st1 = P.seq_states(C4.seqs["out"], P.Ctx(H4, hive, dev4, k4, C4, 0, None, "p", None).v)
    no = act(H4, hive, dev4, "purge"), act(H4, hive, dev4, "purge")
    h0 = n4.d["med"]["hush"]
    trace = []
    evs4 = held(H4, hive, dev4, n4, ah4, 31, each=lambda i: trace.append(n4.body.sedation))
    st2 = P.seq_states(C4.seqs["out"], P.Ctx(H4, hive, dev4, k4, C4, 0, None, "p", None).v)
    exp4 = P.exposure(H4, hive, dev4, 0, k4)
    check(no == (None, "Her air is clean.") and was[0] < 0.25 and [e for _, e in evs4] == ["wake"] and n4.body.sedation == 0.0
          and all(a >= b - 1e-9 for a, b in zip(trace, trace[1:])) and trace[0] <= 0.7 and n4.body.consciousness > 0.9,
          "purged: out cold (%.2f), she clears in half a minute (%.2f, sedation %s)"
          % (was[0], n4.body.consciousness, [round(x, 2) for x in trace[::6]]))
    check(st1[0][0] == "ready" and [x[0] for x in st2] == ["done", "ready"] and exp4["hush"] == exp4["sed"] == 0.0 < was[1]["hush"]
          and n4.d["med"]["hush"] <= h0, "the way down %s -> %s; no more hush (%.3f), no more vapour" % (
              [x[0] for x in st1], [x[0] for x in st2], n4.d["med"]["hush"]))
    H4.s.clock.scale = 10.0
    m0 = dict(n4.d["med"])
    held(H4, hive, dev4, n4, ah4, 60)                        # 12 game hours in clean air
    m1 = n4.d["med"]
    check(abs((m0["plasma"] - m1["plasma"]) - 0.375 / 2) < 0.01 and abs((m0["strain"] - m1["strain"]) - 0.15) < 0.01
          and m1["hush"] < m0["hush"] and dev4["proc"]["purged_t"] <= H4.now() and k4.vals(H4, hive, dev4, 0, n4, {})["r_hush"]
          == "no matter: her air is clean", "in clean air she mends at half the cradle's pace, still faster than outside "
          "(plasma -%.3f, strain -%.3f), and her hush wears off (%.2f -> %.2f)" % (m0["plasma"] - m1["plasma"],
                                                                                   m0["strain"] - m1["strain"], m0["hush"], m1["hush"]))
    dev4["occ"][0] = None                                    # (her place is empty before the leftovers, as in devices)
    k4.on_free(H4, hive, dev4, 0, n4.id, n4, "p", "freed")
    check(not [e for e in n4.body.effects if e[0] == "sedation"] and "purged" not in dev4["proc"],
          "cut down after the purge she comes out clear-headed; the next woman's vapour is on again")
    check([x[1] for x in H4.devices.said] == ["purged", "clear"], "the log: %s" % [x[1] for x in H4.devices.said])
    # the resin: only what has gathered on the cords
    dev4["tray"] = {"resin": 0.6}
    k0 = act(H4, hive, dev4, "resin", None)
    dev4["tray"]["resin"] = 1.4
    k1 = P.why_not(P.Ctx(H4, hive, dev4, k4, C4, None, None, "p", None), C4.verbs["resin"], None)
    check(k0 == "No resin yet." and k1 is None and C4.effects["resin"] == "take:hush_resin:1", "resin: a whole sheet of it, or none")
    # the same half day outside a cradle and inside one
    medc = {"plasma": 0.6, "strain": 0.6, "hoarse": 0.6, "hush": 0.5, "bone": 0.8}
    medo = dict(medc)
    CR.drift(medc, 12.0, CR.IN_CRADLE)
    CR.drift(medo, 12.0)
    ratios = [(0.6 - medc[kk]) / (0.6 - medo[kk]) for kk in ("plasma", "strain", "hoarse")]
    check(all(abs(r - 3.0) < 1e-6 for r in ratios) and medo["hush"] < 0.5 < medc["hush"] and medc["bone"] > medo["bone"] > 0.8,
          "half a day in a cradle against half a day outside: plasma %.3f vs %.3f, hush %.2f vs %.2f, bone %.3f vs %.3f"
          % (medc["plasma"], medo["plasma"], medc["hush"], medo["hush"], medc["bone"], medo["bone"]))


def t_berth():
    print("-- the Transport Rack's berth")
    random.seed(14)
    H = FakeH()
    H.s.clock.scale = 20.0
    hive = a_hive()
    dev = a_device("berth")
    n = woman(11)
    b = n.body
    b.parts["l_thigh"]["hp"] = 20.0
    b.hunger, b.thirst, b.energy, b.bone = 0.3, 0.3, 0.6, 0.8
    b.blood = b.blood_max * 0.9
    before = copy.deepcopy(b.to_json())
    k, ah = put(H, hive, dev, n)
    evs = held(H, hive, dev, n, ah, int(2 * 1200 / 20))
    after = b.to_json()
    moved = sorted(kk for kk in before if before[kk] != after[kk])
    check(moved == ["consciousness"] and abs(b.consciousness - 0.55) < 1e-6 and not b.unconscious,
          "two game days change nothing in her body but a drowsy mind (%s; consciousness %.2f)" % (moved, b.consciousness))
    check(evs == [] and dev["st"] == {"fog": 0.6, "on": True}, "the mist stays thick (%s)" % dev["st"])
    hive["power"] = 0.1
    evs = held(H, hive, dev, n, ah, 3) + held(H, hive, dev, n, ah, 3)
    check([e for _, e in evs] == ["wake"] and dev["st"]["on"] is False and dev["st"]["fog"] < 0.6 and b.consciousness > 0.9,
          "low power thins the mist and she wakes, once (%s, fog %.2f, consciousness %.2f)" % ([e for _, e in evs], dev["st"]["fog"],
                                                                                            b.consciousness))
    hive["power"] = 0.6
    held(H, hive, dev, n, ah, 3)
    check(dev["st"]["on"] is True and abs(b.consciousness - 0.55) < 1e-6, "power back, the mist thickens again")
    from sentient.hollow import panel as P
    v1, v2 = k.vals(H, hive, dev, 0, n, {}), k.vals(H, hive, dev, 0, None, {"med": n.d["med"]})
    check(v1["still"] and v1["mist"] == 1.0 and v1["since"] == v2["since"]
          and v1["since"].startswith("2 days") and "for 2 days" in v1["frozen"],
          "the panel: held still for %s (out of the world too: %s); \"%s\"" % (v1["since"], v2["since"], v1["frozen"]))
    # woken gently from the panel: the mist of her pod alone thins, she comes up over twenty clock seconds and keeps the
    # body she was laid in with; left in it, the mist rises again a game hour later
    H.s.clock.scale = 1.0
    body0 = {kk: vv for kk, vv in b.to_json().items() if kk != "consciousness"}
    check(act(H, hive, dev, "wake") is None and act(H, hive, dev, "wake") == "She is waking.", "wake her: once")
    st1 = P.seq_states(P.compiled(k).seqs["out"], P.Ctx(H, hive, dev, k, P.compiled(k), 0, None, "p", None).v)
    held(H, hive, dev, n, ah, 10)
    half = (round(b.consciousness, 2), k.vals(H, hive, dev, 0, n, {})["mist"])
    held(H, hive, dev, n, ah, 11)
    st2 = P.seq_states(P.compiled(k).seqs["out"], P.Ctx(H, hive, dev, k, P.compiled(k), 0, None, "p", None).v)
    check(0.7 < half[0] < 0.8 and 0.4 <= half[1] <= 0.6 and b.consciousness >= 0.94 and dev["st"]["fog"] == 0.0
          and [x[0] for x in st1] == ["run", "locked"] and [x[0] for x in st2] == ["done", "ready"]
          and act(H, hive, dev, "wake") == "She is awake.",
          "woken: half way after 10 s %s, wide awake after 21 (%.2f), the lid clear; the way out %s -> %s"
          % (half, b.consciousness, [x[0] for x in st1], [x[0] for x in st2]))
    check(body0 == {kk: vv for kk, vv in b.to_json().items() if kk != "consciousness"}, "her body is as it was laid in")
    H.s.clock.scale = 20.0
    held(H, hive, dev, n, ah, 5)
    check(dev["st"]["on"] is True and k.vals(H, hive, dev, 0, n, {})["still"] and [x[1] for x in H.devices.said][-2:] == ["wake", "mist"],
          "left in the pod, the mist rises again after a game hour (the log: %s)" % [x[1] for x in H.devices.said])
    # the charge: only an empty pod's, and no mist until a Wright charges it again
    k2 = P.why_not(P.Ctx(H, hive, dev, k, P.compiled(k), 0, None, "p", None), P.compiled(k).verbs["drain"], None)
    dev["occ"][0] = None
    k.on_free(H, hive, dev, 0, n.id, n, "p", "freed")
    drained = act(H, hive, dev, "drain", None)
    k.work(H, hive, dev, 1.0, H.now())
    check(k2 == "Only with nobody in it." and drained is None and dev["on"] is False and dev["st"]["on"] is False and dev["st"]["fog"] == 0.0
          and dev["proc"]["stopped"] is True and act(H, hive, dev, "drain", None) == "It has no charge left."
          and k.vals(H, hive, dev, None, None, None)["field"] == "drained",
          "drained: only when empty (%s), no mist, off" % k2)
    check(not k.restart(H, hive, dev, "p") and k.restart(H, hive, dev, "hive") and dev["on"] is True and dev["st"] == {"fog": 0.6, "on": True}
          and not dev["proc"].get("stopped"), "never recharged by the player; a Wright's round charges it again")
    dev["cfg"] = {"fog": 0.3}
    k.field(hive, dev, H.now())
    C = P.compiled(k)
    check(k.fog(dev) == 0.3 and dev["st"]["fog"] == 0.3
          and [P.clean_cfg(C, {"fog": 7, "glow": "red"}, {"glow": "#112233"})[kk] for kk in ("fog", "glow")] == [1.0, "#112233"],
          "looks: the lid's fog 0-1, the underside's glow, cleaned")
    dev["cfg"] = {}
    k.field(hive, dev, H.now())
    check(k.stasis and k.needs_power and k.snap(H, dev, 0, n, ah) == {"fog": 0.6}, "stasis, needs power, snap {fog}")


def t_background():
    from sentient.hollow import devices as D
    print("-- out of the world")
    random.seed(15)

    def run(kind, steps, dtc, med0):
        H = FakeH()
        hive = a_hive()
        dev = a_device(kind)
        k = D.KINDS[kind]
        dev["occ"][0] = "c9"
        sm = {"alive": True, "med": copy.deepcopy(med0)}
        H.s.npcs.index["c9"] = sm
        worst = {"plasma": 0.0, "bone": 1.0, "bl": 0.0}
        for _ in range(steps):
            H.s.clock.t += dtc
            k.work(H, hive, dev, dtc, H.s.clock.t)
            k.bg(H, hive, dev, 0, "c9", sm, dtc, H.s.clock.t)
            m = sm["med"]
            worst["plasma"] = max(worst["plasma"], m.get("plasma", 0.0))
            worst["bone"] = min(worst["bone"], m.get("bone", 1.0))
            worst["bl"] = max(worst["bl"], m.get("bl", 0.0))
        k.work(H, hive, dev, 0.0, H.s.clock.t)
        return sm["med"], dev["st"], hive["stats"], worst
    med0 = {"plasma": 0.0, "bone": 1.0, "hush": 0.5, "strain": 0.6, "hoarse": 0.7, "bl": 0.05, "bl_t": 1000.0, "bmax": 4000}
    for kind, keys in (("frame", ("plasma", "hush", "strain", "draw")), ("cocoon", ("bone", "hush")), ("cradle", ("hush", "strain", "hoarse")),
                       ("berth", ("plasma", "hush", "strain", "bone"))):
        a = run(kind, 1, 1200.0, med0)
        b = run(kind, 1200, 1.0, med0)
        diffs = {kk: (round(a[0].get(kk, 0), 3), round(b[0].get(kk, 0), 3)) for kk in keys}
        close = all(abs(x - y) <= (5.0 if kk == "draw" else 0.01) for kk, (x, y) in diffs.items())
        stc = all(abs(float(a[1][kk]) - float(b[1][kk])) <= 0.01 for kk in a[1] if isinstance(a[1][kk], (int, float)) and kk != "gk")
        ok_range = a[3]["plasma"] <= 1.0 and a[3]["bone"] >= 0.6 and a[3]["bl"] <= 0.32 + 1e-9
        check(close and stc and ok_range and a[2] == b[2], "%s: a day in one step lands where 1200 one-second steps do %s, st %s"
              % (kind, diffs, {kk: (a[1][kk], b[1][kk]) for kk in a[1]}))
    hard = dict(med0, bl=0.3)
    a = run("frame", 5, 1200.0, hard)
    b = run("frame", 600, 10.0, hard)
    check(max(a[3]["bl"], b[3]["bl"]) <= 0.32 + 1e-9 and b[3]["bl"] > 0.3 and max(a[3]["plasma"], b[3]["plasma"]) <= 0.6 + 1e-6
          and abs(a[0]["draw"] - b[0]["draw"]) < 10, "background days from a 0.3 loss never pass the stop (worst loss %.3f, deficit "
          "%.3f; %.0f ml in day steps, %.0f in 10 s steps)" % (b[3]["bl"], b[3]["plasma"], a[0]["draw"], b[0]["draw"]))

    # back in the world: the background's work becomes her body's
    for kind in ("frame", "cocoon", "cradle", "berth"):
        H = FakeH()
        hive = a_hive()
        dev = a_device(kind)
        n = woman(3, "c7")
        k, ah = put(H, hive, dev, n)
        held(H, hive, dev, n, ah, 30)
        sm = H.s.npcs.index[n.id]
        del H.s.npcs.active[n.id]
        loss_in, blood_in = n.body.blood_loss, n.body.blood
        for _ in range(15):                                   # five game hours of far beats
            H.s.clock.t += 20.0
            k.work(H, hive, dev, 20.0, H.s.clock.t)
            k.bg(H, hive, dev, 0, n.id, sm, 20.0, H.s.clock.t)
        bgm = dict(sm["med"])
        H.s.npcs.active[n.id] = n
        k.catch_up(H, hive, dev, 0, n, ah, H.s.clock.t - ah["last"], H.s.clock.t)
        m = n.d["med"]
        if kind == "frame":
            check(bgm.get("draw", 0) > 300 and abs(n.body.blood_loss - bgm["bl"]) < 0.002 and abs(m["plasma"] - bgm["plasma"]) < 1e-6
                  and "draw" not in m, "frame: back in the world her blood takes the background's draw (loss %.3f -> %.3f, %.0f ml drawn away)"
                  % (loss_in, n.body.blood_loss, bgm.get("draw", 0)))
        elif kind == "cocoon":
            check(abs(n.body.bone - bgm["bone"]) < 1e-6 and n.body.bone < 0.86, "cocoon: her bone follows the background's (%.3f)" % n.body.bone)
        elif kind == "cradle":
            check(m["hush"] > 0.15 and n.body.sedation >= 0.0 and n.body.consciousness <= 0.45,
                  "cradle: the hush built while away (%.2f), she comes back drowsy (%.2f)" % (m["hush"], n.body.consciousness))
        else:
            check(n.body.blood == blood_in and abs(n.body.consciousness - 0.55) < 1e-6, "berth: nothing moved, drowsy in the mist")

    # halted while she is away: the gland's blood runs back on her blood clock, and her body takes it on return
    H = FakeH()
    hive = a_hive()
    dev = a_device("frame")
    n = woman(3, "c8")
    k, ah = put(H, hive, dev, n)
    held(H, hive, dev, n, ah, 90)
    sm = H.s.npcs.index[n.id]
    del H.s.npcs.active[n.id]
    fill, loss_in = dev["proc"]["fill"], n.body.blood_loss
    check(act(H, hive, dev, "halt") is None, "halted while she is out of the world")
    for _ in range(2):
        H.s.clock.t += 20.0
        k.work(H, hive, dev, 20.0, H.s.clock.t)
        k.bg(H, hive, dev, 0, n.id, sm, 20.0, H.s.clock.t)
    H.s.npcs.active[n.id] = n
    k.catch_up(H, hive, dev, 0, n, ah, H.s.clock.t - ah["last"], H.s.clock.t)
    back = fill / n.body.blood_max
    check(fill > 300 and abs(n.body.blood_loss - (loss_in - back - 0.02 * 40 / 50.0)) < 0.004,
          "halted out of the world, the gland's %.0f ml come back to her (loss %.3f -> %.3f)" % (fill, loss_in, n.body.blood_loss))
    # an old blood clock never refills a wound she took since
    H = FakeH()
    hive = a_hive()
    dev = a_device("cradle")
    n = woman(4, "c10")
    n.d["med"].update({"bl": 0.0, "bl_t": 0.0, "mt": 0.0})
    n.body.blood = n.body.blood_max * 0.75
    H.s.npcs.index[n.id] = {"alive": True, "med": dict(n.d["med"])}
    ah = {"dev": dev["id"], "kind": "cradle", "slot": 0, "t": H.now(), "last": H.now()}
    n.d["ahold"] = ah
    dev["occ"][0] = n.id
    H.s.clock.t += 50.0
    D.KINDS["cradle"].catch_up(H, hive, dev, 0, n, ah, 50.0, H.s.clock.t)
    check(abs(n.body.blood_loss - 0.23) < 0.002, "an old blood clock never refills a wound (loss 0.25, an hour later %.3f)" % n.body.blood_loss)


# ====================================================================================================== (b) a world
class FakeWS:
    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)

    def send_text(self, t):
        if '"ents"' in t[:40]:                     # (the snapshots of the people: kept, a few at a time)
            try:
                self.out.append(json.loads(t))
            except ValueError:
                pass
            if len(self.out) > 400:
                del self.out[:200]


def t_world(seed):
    from sentient.app import App
    from sentient.persist import writer
    print("-- in a world with hives")
    data = tempfile.mkdtemp(prefix="hollow_body_")
    t0 = time.time()
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        _, wname = app.new_world({"name": "Hollow Body", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s = app.session
        s.stop()
        ws = FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join"})
        H = s.hollow
        for i in range(800):
            s._tick(0.05)
            if H.rolled and not getattr(H, "_found_q", None) and i > 60:
                break
        print("     world made and hives founded in %.1f s: %s" % (time.time() - t0, [(h["id"], h["size"], h["doctrine"]) for h in H.hives.values()]))

        def occupied(h, kind):
            return [d for d in H.devices.devices_of(h, kind) if any(d["occ"])]
        hive = max(H.hives.values(), key=lambda h: (bool(occupied(h, "frame")) and bool(occupied(h, "cocoon")),
                                                       len(occupied(h, "frame"))))
        check(occupied(hive, "frame") and occupied(hive, "cocoon"), "the hive %s holds women in frames and cocoons" % hive["id"])
        p = s.player
        mgr = s.npcs
        fdev = occupied(hive, "frame")[0]
        cdev = occupied(hive, "cocoon")[0]
        a = fdev["a"]
        p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 1.5]          # in the frames' lane, a step from the frame
        w = s.world
        cx, cz = int(a[0]) >> 4, int(a[2]) >> 4
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                w.request(cx + dx, cz + dz)
        for dx in range(-4, 5):
            for dz in range(-4, 5):
                w.wait_chunk(cx + dx, cz + dz, 60)
        for _ in range(120):
            s._tick(0.05)
        fid, cid = fdev["occ"][0] or next(o for o in fdev["occ"] if o), cdev["occ"][0] or next(o for o in cdev["occ"] if o)
        for nid in (fid, cid):
            if nid not in mgr.active:
                H.activate(nid)
        for _ in range(40):
            s._tick(0.05)
        fn, cn = mgr.active.get(fid), mgr.active.get(cid)
        check(fn is not None and (fn.d.get("ahold") or {}).get("dev") == fdev["id"] and cn is not None
              and (cn.d.get("ahold") or {}).get("dev") == cdev["id"], "the woman in the frame and the woman in the cocoon are in the world")
        if fn is None or cn is None:
            return
        snap = [e for m in ws.out if m.get("t") == "ents" for e in m.get("list") or () if e.get("id") == fid and e.get("hold")]
        check(snap and snap[-1]["hold"].get("k") == "frame" and "flow" in snap[-1]["hold"] and "gem" in snap[-1]["hold"],
              "her snapshot's hold carries the frame's flow and gem (%s)" % ((snap[-1]["hold"] if snap else None),))
        # a fresh session from here (whatever the background left her with), and time sped up ten times
        fdev["st"]["on"] = True
        fp = fdev.get("proc") or {}
        fp.update({"done": False, "ml": 0.0})
        fn.d.setdefault("med", {})["plasma"] = 0.0
        fn.body.blood = fn.body.blood_max
        bone0 = cn.body.bone
        gems0 = hive["stats"].get("gems", 0)

        def gem_count():
            n_ = 0
            for e in s.entities.items.values():
                if str(e.item.get("k", "")).startswith("gem_") and math.hypot(e.pos[0] - hive["x"], e.pos[2] - hive["z"]) < 60:
                    n_ += e.item.get("n", 1)
            for c in hive["a"].get("vaults") or ():
                t = w.get_tile(c[0], c[1], c[2]) or {}
                for it in t.get("inv") or ():
                    if it and str(it.get("k", "")).startswith("gem_"):
                        n_ += it.get("n", 1)
            for it in hive.get("vault_q") or ():
                if str(it.get("k", "")).startswith("gem_"):
                    n_ += it.get("n", 1)
            return n_
        g_before = gem_count()
        s.clock.scale = 10.0
        peak = 0.0
        tt = time.time()
        for i in range(600):
            s._tick(0.05)
            if fn.alive:
                peak = max(peak, fn.body.blood_loss)
        sec = time.time() - tt
        s.clock.scale = 1.0
        made = hive["stats"].get("gems", 0) - gems0
        print("     30 s of the hive at ten times speed (300 clock s) in %.1f s (%.1f ms a tick, %d people in the world)"
              % (sec, sec / 600 * 1000, len(mgr.active)))
        check(fn.alive and peak > 0.12 and (fn.d.get("med") or {}).get("plasma", 0) > 0.3,
              "her blood falls (peak loss %.3f) and her plasma deficit rises (%.2f)" % (peak, fn.d["med"].get("plasma", 0)))
        check(made >= 2 and gem_count() - g_before >= made, "gems set and come down the line or go to a vault (%d made, %d found)"
              % (made, gem_count() - g_before))
        check(cn.body.bone < bone0 - 0.1 and abs(cn.d["med"]["bone"] - cn.body.bone) < 0.002,
              "the cocoon takes her bone down (%.3f -> %.3f)" % (bone0, cn.body.bone))
        # the panel, through the framework (panel v2: the frame's own table, CONTROLS 4.4.2) - the halt
        spec = H.devices.panel_spec(hive, fdev, p.id)

        def walk(ws):
            for w_ in ws or ():
                yield w_
                yield from walk(w_.get("kids"))
        wids = {w_["w"]: w_ for t_ in spec.get("tabs") or () for w_ in walk(t_.get("kids"))}
        steps = [st["id"] for st in (wids.get("seq.out") or {}).get("steps") or ()]
        vals = spec.get("vals") or {}
        check(spec.get("pv") == 2 and steps == ["halt", "rinse", "free"] and {"a.halt", "a.choke", "a.gem", "d.pumps", "a.override"}
              <= set(wids) and "a.free" not in wids and {"deficit", "gland", "session", "draw"} <= set(vals),
              "the panel (v2): the way out is a sequence %s; its levers %s" % (steps, sorted(x for x in wids if x[:2] in ("a.", "d."))))
        p.pos = [a[0] + 0.5, a[1] + 0.01, a[2] - 1.5]
        fdev["st"]["on"] = True
        fp = fdev.get("proc") or {}
        fp.update({"done": False, "ml": 0.0})
        fn.d["med"]["plasma"] = 0.0
        for _ in range(60):
            s._tick(0.05)
        # (an act is taken only from a panel that offered it: the halt sits on its Tamper tab, a device-level verb)
        H.devices.on_message(conn, {"t": "hdev_open", "pos": list(a), "tab": "tamper"})
        H.devices.on_message(conn, {"t": "hdev_act", "pos": list(a), "a": "halt", "slot": None})
        ml0 = fdev["proc"]["ml"]
        for _ in range(100):
            s._tick(0.05)
        check(fdev["st"]["on"] is False and fdev["proc"]["ml"] == ml0, "'Halt the draw' from the panel stops it (%.0f ml)" % ml0)
        # saved and loaded: the devices' state is kept
        keep = {d["id"]: copy.deepcopy(d["st"]) for d in hive["devices"].values() if d["kind"] in ("frame", "cocoon", "cradle", "berth")}
        hid = hive["id"]
        app.unload()
        app.load_world(wname)
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        s2 = app.session
        s2.stop()
        h2 = s2.hollow.hives.get(hid) or {}
        back = {d["id"]: d["st"] for d in (h2.get("devices") or {}).values() if d["id"] in keep}
        check(back == keep, "saved and loaded, %d body devices keep their state (frame %s, cocoon %s)"
              % (len(keep), back.get(fdev["id"]), back.get(cdev["id"])))
        print("     the world part took %.0f s" % (time.time() - t0))
    finally:
        try:
            app.unload()
        except Exception:
            pass
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


def main():
    """python3 -B tests/test_hollow_body_devices.py [seed] [--unit] [--only frame,cradle]  (--unit: no world)"""
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    only = next((a.split("=", 1)[1] if "=" in a else sys.argv[sys.argv.index(a) + 1] for a in sys.argv if a.startswith("--only")), "")
    only = [o for o in only.split(",") if o]
    seed = next((int(a) for a in args if a.isdigit()), 777)
    t0 = time.time()
    for fn in (t_load, t_bone, t_frame, t_cocoon, t_cradle, t_berth, t_background):
        if only and fn.__name__[2:] not in only:
            continue
        tt = time.time()
        fn()
        print("     (%.1f s)" % (time.time() - tt))
    if "--unit" not in sys.argv and not only:
        t_world(seed)
    print("%s in %.0fs" % ("ALL OK" if not FAILS else "%d FAILED" % len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
