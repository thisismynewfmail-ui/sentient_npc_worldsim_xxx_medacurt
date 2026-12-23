"""The real session of the per-kind runner (tests/test_hollow_kind.py --world): a new world without a language model, a small
factory hive founded through the overseer's own message (F6), the player at the machine, a browser's socket to hear what the
server says - and no stand-in anywhere.  One session serves every kind asked for, a scene each:

    stands   its block is in the world, its record whole, a place in front of it to stand on
    held     somebody is in it: whom the hive's founding brought, else a woman the Cantor puts there; she is where its pose has her
    lives    its panel open for 30 real seconds, every tab and place looked at: never closed under the player, no spec over 16 KB
    chore    one of its chores comes due, is done by the hive's own, and is over
    away     the player goes and she leaves the world with him, held all the while; he comes back, and so does she
    release  her release worked through on the panel: she is out, on her feet on free ground, no worse than before the act that
             freed her
    own      world(ctx, w) of the kind's own file
    loop     no error in the game's loop meanwhile, nothing of her body put back by the monitor or the framework's guard

w is a kinds.Bed of the real session: .app .s .H .hive .dev .k .player .conn .women, .ticks(n) (twenty a real second), .go(pos),
.panel(slot), .act(verb, slot), .run(clock seconds), .open_chores(), .do(job) ... - so a REACH function made for a bed works here.
A kind whose row is not live is lent the flag for the session (this process only: its founding is then worked out in a thread of
this process, not in the worker the game starts for it)."""
import concurrent.futures as cf
import contextlib
import json
import math
import os
import random
import shutil
import tempfile
import time
import traceback
import zlib

import kinds as K
from kinds import D, ECO, GH, KS, P
from sentient.core import errors
from sentient.hollow import background as BG

LIVES = 30.0                # real seconds a panel stays open
WORLDS = 4                  # worlds tried, seed after seed, until a small factory hive finds room in one
AWAY = 45.0                 # clock seconds she is held out of the world, the player gone
SPEC_MAX = 16384            # bytes of an hdev_open


class Socket:
    """A browser's socket: what the server sends it (the chunks, the crowds and the clock left out)."""
    QUIET = ('{"t":"ents"', '{"t":"hud"', '{"t":"chunk', '{"t":"npcs"')

    def __init__(self):
        self.out = []

    def send_json(self, m):
        self.out.append(m)

    def send_text(self, t):
        if t.startswith(self.QUIET):
            return
        try:
            self.out.append(json.loads(t))
        except ValueError:
            pass

    def of(self, t):
        return [m for m in self.out if isinstance(m, dict) and m.get("t") == t]


class Window(K.Panel):
    """The machine's panel in a browser of its own: every message through the session's door."""

    def __init__(self, bed, dev=None, slot=None, tab=None):
        self.ws = Socket()
        self.open = True
        super().__init__(bed, dev, slot, tab, bed.app.connect(self.ws))

    def _send(self, m):
        n0 = len(self.ws.out)
        self.bed.s._handle(self.conn, m)
        return [x for x in self.ws.out[n0:] if isinstance(x, dict)]

    def _last(self, t):
        for x in reversed(self.ws.out):
            if isinstance(x, dict) and x.get("t") == t:
                return x
        return None

    def close(self):
        if self.open:
            self.open = False
            super().close()
            self.bed.app.disconnect(self.conn)


class Held(K.Her):
    """A woman of the real session."""

    @property
    def rec(self):
        n = self.n
        return n.d if n is not None else self.bed.s.npcs.load_record(self.nid)

    @property
    def said(self):
        return [m.get("text", "") for m in self.bed.sent if isinstance(m, dict) and m.get("id") == self.nid and m.get("text")]


def world_code():
    """A number for the code a world is made with: everything of the server but the Hollow (the kept world has no hive in it)."""
    n = 0
    for at, dirs, files in os.walk(os.path.join(K.ROOT, "sentient")):
        dirs[:] = sorted(d for d in dirs if d not in ("hollow", "__pycache__"))
        for f in sorted(files):
            if f.endswith(".py"):
                with open(os.path.join(at, f), "rb") as fh:
                    n = zlib.crc32(fh.read(), n)
    return n


class Session:
    """The world and its hive.  keep: a folder where the world is kept, before any hive is in it, and taken from the next time (the
    same seed, the same code but for the Hollow's); None: a new one, thrown away after the run."""

    def __init__(self, kinds, seed, say, keep=None):
        self.kinds, self.seed, self.say, self.keep = list(kinds), seed, say, keep
        self.data = tempfile.mkdtemp(prefix="hollow_kind_world_")
        self.app = self.s = self.H = None
        self.hives = []
        self.beats = 0
        self.lent = [k for k in self.kinds if not KS.SPECS[k]["live"]]
        self._undo = []
        self.t0 = time.time()

    # -- the world
    def start(self):
        from sentient.app import App
        from sentient.persist import writer
        name, how = "One machine", "a new world"
        kept = os.path.join(self.keep, "world_%d_%08x" % (self.seed, world_code())) if self.keep else None
        if kept and os.path.isdir(kept):
            shutil.copytree(kept, self.data, dirs_exist_ok=True)
            how = "the world kept in %s" % kept
        app = self.app = App(K.ROOT, self.data)
        app.settings["llm"]["enabled"] = False
        app.settings.setdefault("gameplay", {})["autosave_minutes"] = 0

        def job(started):
            while started and not (app.job.get("done") or app.job.get("error")):
                time.sleep(0.1)
            if not started or app.job.get("error"):
                raise RuntimeError("no world: %s" % (app.job.get("error") or "a job of the app is running"))
        if how == "a new world":
            job(app.new_world({"name": name, "seed": self.seed, "size": 2048, "party": False, "world": {"hollow": "off"}})[0])
            if kept:
                app.unload()
                writer.flush()
                os.makedirs(self.keep, exist_ok=True)
                tmp = tempfile.mkdtemp(prefix="part_", dir=self.keep)
                shutil.copytree(self.data, tmp, dirs_exist_ok=True)
                try:
                    os.rename(tmp, kept)
                except OSError:                     # (another run was quicker)
                    shutil.rmtree(tmp, ignore_errors=True)
        if kept:
            job(app.load_world(name))
        s = self.s = app.session
        s.stop()                                    # (ticked by this file, never by its own clock)
        self.H = s.hollow
        self.ws = Socket()
        self.conn = app.connect(self.ws)
        s._handle(self.conn, {"t": "join", "mature": True})
        p = s.player
        p.body.immortal = True
        p.gamemode = "survival"
        self.home = list(p.pos)
        self.load(p.pos, 2)
        self.ticks(40)
        for key in ("hive_sigil", "iron_ingot", "iron_sword", "chitin_plate", "bread", "apple", "lumen_cell"):
            if K.I.get(key) is not None:
                p.inv.add(K.I.make(key, 4 if K.I.stack_size(key) > 3 else 1))
        self._count_beats()
        self.say("ok", "%s, of seed %d, no language model, the player in it in survival (%.0f s)" % (how, self.seed, time.time() - self.t0))

    def _count_beats(self):
        from sentient.hollow import beat2
        was = beat2.run

        def run(*a, **kw):
            self.beats += 1
            return was(*a, **kw)
        beat2.run = run
        self._undo.append(lambda: setattr(beat2, "run", was))

    def ticks(self, n):
        for _ in range(int(n)):
            self.s._tick(0.05)

    def load(self, pos, r=2):
        """The chunks round a place, there now."""
        w = self.s.world
        cx, cz = int(pos[0]) >> 4, int(pos[2]) >> 4
        keys = [(cx + i, cz + j) for i in range(-r, r + 1) for j in range(-r, r + 1)]
        for key in keys:
            w.request(*key)
        for key in keys:
            w.wait_chunk(key[0], key[1], 60)

    # -- the hive
    def found(self, size, need):
        """A factory hive of this size, asked for as the overseer asks (hollow_admin, hive_found) at one town after another until
        one has the room.  The hive (None: nowhere)."""
        H, p = self.H, self.s.player
        if self.lent and getattr(H, "found_pool", None) is None:
            H.found_pool = cf.ThreadPoolExecutor(1)         # (a lent flag is this process's: found.pool_of keeps the pool it finds)
        towns = sorted([t for t in self.s.towns if not t.get("destroyed")], key=lambda t: math.hypot(t["x"] - p.pos[0], t["z"] - p.pos[2]))
        t0 = time.time()
        for t in towns:
            was = set(H.hives)
            self.s._handle(self.conn, {"t": "hollow_admin", "op": "hive_found", "size": size, "doctrine": "labor",
                                       "pos": [t["x"], t.get("y", 64), t["z"]]})
            for _ in range(400):
                self.ticks(1)
                if not H.jobs:
                    break
            new = [h for h in H.hives.values() if h["id"] not in was]
            if new:
                break
        else:
            return None
        hive = new[0]
        eco = hive.get("eco")
        if not (isinstance(eco, dict) and eco.get("line")):
            ECO.init_eco(hive, H.plans.get(hive["id"]), now=H.now())
            for dev in hive["devices"].values():
                dev.setdefault("svc_t", round(H.now(), 1))
            self.say("skip", "its ledger: this tree's founding gives a factory hive none yet (WP-30), the runner did (economy.init_eco)")
        ECO.invalidate(hive)
        self.hives.append(hive)
        have = {d["kind"] for d in hive["devices"].values()}
        self.say("ok", "a %s factory hive near %s, asked for with the overseer's own message: %d machines of %d kinds, %d people in it (%.0f s)" % (
            size, t.get("name"), len(hive["devices"]), len(have), sum(1 for d in hive["devices"].values() for o in d.get("occ") or () if o),
            time.time() - t0))
        return hive

    def place(self, ctx):
        """The kind's machine (somebody in it, if any has): a Place, or None."""
        best = None
        for size in ("small", "medium", "large"):
            for hive in self.hives:
                for dev in hive["devices"].values():
                    if dev["kind"] == ctx.kind and not dev.get("broken") and (best is None or sum(map(bool, dev["occ"])) > sum(map(bool, best[1]["occ"]))):
                        best = hive, dev
            if best is not None:
                return Place(self, ctx, *best)
            if not any(h.get("size") == size for h in self.hives):
                self.found(size, ctx.kind)
        return None

    def stop(self):
        for f in self._undo:
            f()
        try:
            if self.app is not None:
                self.app.unload()
        finally:
            from sentient.persist import writer
            writer.flush()
            shutil.rmtree(self.data, ignore_errors=True)


class Place(K.Bed):
    """The machine in the real session, with a bed's words for it."""

    def __init__(self, real, ctx, hive, dev):
        self.real, self.ctx, self.kind = real, ctx, ctx.kind
        self.app, self.s, self.H, self.hive, self.dev = real.app, real.s, real.H, hive, dev
        self.player, self.conn = real.s.player, real.conn
        self.k = D.KINDS[self.kind]
        self.flags = frozenset(K.will_flags(self.kind))
        self.BY = hive.get("cantor") or "hive"
        self.gen, self.halted, self._n, self._frac, self.beat_h = 2, False, 0, 0.0, 0.0
        self.events, self.minds, self.panels, self.log = [], [], [], []
        self.pins, self.holds, self.women, self.others, self.tally, self._goods0 = {}, {}, {}, {}, {}, {}
        self.t0 = self.now
        K._TALLY[id(hive["eco"])] = self.tally
        self.see()

    # -- what a bed reads from its stand-ins
    @property
    def sent(self):
        return self.real.ws.out

    @property
    def io(self):
        return {}

    @property
    def items(self):
        return [dict(x) for x in self.hive.get("vault_q") or ()]

    def see(self):
        """Whoever is in the machine now, known by name."""
        for nid in self.dev["occ"]:
            if nid and nid not in self.women:
                self.women[nid] = Held(self, nid)
        return self.women

    def window(self, dev=None, slot=None, tab=None):
        return Window(self, dev, slot, tab)

    # -- the player
    def go(self, pos):
        """The player there, the ground under him loaded, standing."""
        self.real.load(pos, 2)
        self.player.pos, self.player.vel = [float(x) for x in pos], [0.0, 0.0, 0.0]
        return self

    def beside(self, dev=None):
        dev = dev or self.dev
        st = dev.get("stand") or dev["a"]
        spot = [st[0] + 0.5, st[1] + 0.01, st[2] + 0.5]
        if math.dist(self.player.pos, spot) > 0.5:
            self.go(spot)

    def away(self):
        self.go(self.real.home)

    # -- time
    def ticks(self, n):
        """n ticks of the session, the player standing where he stands."""
        p, spot = self.player, list(self.player.pos)
        for _ in range(int(n)):
            if self.holds:
                self._hold_ledger()
            for nid, pin in self.pins.items():
                if pin and self.women[nid].n is not None:
                    self.women[nid].set(**pin)
            p.pos, p.vel = list(spot), [0.0, 0.0, 0.0]
            self.s._tick(0.05)
        self.see()

    def _real(self, secs):
        self.ticks(math.ceil(float(secs) / 0.05 - 1e-9))

    def wait(self, real):
        self._real(float(real) + 0.05)

    def run(self, secs, scale=None, step=None, every=None, hive="work", until=None):
        """The session on by secs clock seconds at the clock's own scale (or `scale`)."""
        clock = self.s.clock
        was = clock.scale
        try:
            clock.scale = float(scale or was)
            for _ in range(math.ceil(float(secs) / (0.05 * clock.scale) - 1e-9)):
                self.ticks(1)
                if until is not None and until(self):
                    return True
        finally:
            clock.scale = was
        return False

    def far(self, *a, **kw):
        raise NotImplementedError("a real session has no closed form: bed.far belongs to checks(ctx)")

    # -- people
    def woman(self, who="rested", **over):
        """A woman of this world, grown, standing in front of the machine."""
        from sentient.life.npc import make_npc
        mgr = self.s.npcs
        prof = dict(K.PROFILES[who], **over)
        rng = self.ctx.rng("world:%s:%d" % (who, len(self.women)))
        self.beside()
        nid, spot = mgr.new_id(), list(self.player.pos)
        d = make_npc(rng, nid, None, self.s.hist, sex="f", age=float(prof.pop("age", rng.uniform(22.0, 45.0))))
        d["pos"] = list(spot)
        mgr._register(d)
        mgr._write(d)
        if mgr.activate(nid, at=spot) is None:
            raise K.Refused("nobody could come to it")
        her = self.women[nid] = Held(self, nid)
        her.set(**prof)
        if who == "rested" and "woman" in self.ctx.reach:
            self.ctx.reach["woman"](self, her, 0.0)
        return her

    def _to_record(self, her):
        if her.n is not None:
            self.s.npcs.release(her.nid)

    def come(self, her):
        if her.n is None:
            self.s.npcs.activate(her.nid)
        return her

    def unit(self, caste="wright"):
        """One of the hive's own of that caste, else its unseen hand."""
        got = self.H.units_of(self.hive, caste)
        return got[0] if got else "hive"

    def free_cell(self, pos):
        """Is there room for somebody to stand at a place: ground under it, nothing solid at her feet or her head?"""
        from sentient.world import blocks as B
        x, y, z = int(math.floor(pos[0])), int(math.floor(pos[1] + 0.05)), int(math.floor(pos[2]))
        w = self.s.world
        full = [bool(B.SOLID[w.get(x, y + i, z)]) for i in (-1, 0, 1)]
        return (full[0] or bool(B.SOLID[w.get(x, y - 2, z)])) and not full[1] and not full[2]


# ====================================================================== the scene
def trouble(e0):
    """The errors met since errors.counts() gave e0: [(how often, what and where, the files its last frames stand in)]."""
    files = {}
    for sig in list(getattr(errors, "_seen", None) or {}):
        files.setdefault("%s at %s" % (sig[0], errors._where(sig)), set()).update(f[0] for f in sig[1:])
    return [(n - e0.get(key, 0), key, files.get(key) or set()) for key, n in errors.counts().items() if n > e0.get(key, 0)]


def scene(r, w):
    """One kind in the real session: every step a line of the Run r (its at: "W")."""
    e0, m0, g0 = dict(errors.counts()), sum(P.MONOTONE.values()), dict(D.GUARDED)
    w.beside()
    w.ticks(40)
    stands(r, w)
    her = held(r, w)
    lives(r, w)
    chore(r, w)
    if her is not None and her.held:
        away(r, w, her)
    if her is not None and her.held:
        release(r, w, her)
    elif her is not None:
        r.skip("her release: she is out already (%s)" % ((her.rec or {}).get("escaped") and "she got away" or "the machine or the floor let her go"))
    if r.mod is not None and hasattr(r.mod, "world"):
        r.mod.world(w.ctx, w)
        for ok, what in w.ctx.results:
            r.ok(ok, "world(ctx, w): %s" % what)
    bad = trouble(e0)
    mine = "dev_%s.py" % r.kind
    r.ok(not bad, "no error in the game's loop meanwhile" if not bad else "; ".join(
        "%d x %s%s" % (n, what, "" if mine in files else " (not in %s: %s)" % (mine, ", ".join(sorted(files)))) for n, what, files in bad[:4]))
    m1 = sum(P.MONOTONE.values())
    r.ok(m1 == m0, "the monitor of the panel's hands put nothing of hers back" if m1 == m0 else
         "a player's verb made something of hers worse and the monitor put it back, %d times (panel.MONOTONE: %s)" % (m1 - m0, dict(P.MONOTONE)))
    g1 = {k: n - g0.get(k, 0) for k, n in D.GUARDED.items() if n > g0.get(k, 0) and k[0] == r.kind}
    r.ok(not g1, "the framework's guard put back nothing of its doing" if not g1 else
         "the framework's guard put back what it did to her (devices.GUARDED): %s" % "; ".join("%s x%d" % (" ".join(map(str, k[1:])), n) for k, n in g1.items()))


def stands(r, w):
    from sentient.world import blocks as B
    dev, a = w.dev, w.dev["a"]
    got, want = w.s.world.get(*a), B.HOLLOW_DEVICE.get(r.kind)
    r.ok(got == want, "%s stands in the hive (deck %s, %s, %d places): its block at %s" % (dev["id"], dev.get("deck"), dev.get("hall"), len(dev["occ"]), a)
         if got == want else "at %s, the anchor of %s, stands block %s, not its own %s" % (a, dev["id"], got, want))
    lack = sorted(set(KS.field(r.kind, "st", 2) or {}) - set(dev.get("st") or {}))
    r.ok(not lack, "its record holds everything st0 names" if not lack else "its record lacks %s, which st0 names" % ", ".join(lack))
    st = dev.get("stand")
    r.ok(st is not None and w.free_cell(st), "there is room to stand in front of it (%s)" % (st,) if st is not None and w.free_cell(st) else
         "nobody can stand at its stand %s" % (st,))


def promised(r, w):
    """Nobody is in it and every place of it is kept for somebody the hive is bringing (a pending move, dev["res"]): she is waited
    for, two game hours at most.  Where no beat of the ledger runs nothing lands a move, and the promise is let go."""
    for nid in {x for x in w.dev.get("res") or () if x}:
        if w.real.beats:
            m = BG.pending(w.hive, nid) or {}
            w.run(min(2 * GH, max(0.0, float(m.get("eta") or 0.0) - w.now) + 10.0), scale=5.0, until=lambda w: any(w.dev["occ"]))
        if any(w.dev["occ"]):
            return
        BG.cancel(w.H, w.hive, nid)
        BG.unreserve(w.dev, nid=nid)
        r.skip("%s, whom the hive meant to bring here, %s: her place is given to another" % (
            nid, "did not come in time" if w.real.beats else "cannot come: no beat of this tree lands a move (WP-30)"))


def held(r, w):
    """Somebody in it, in the world: Held, or None for a machine that holds nobody."""
    if not r.k.holds:
        r.skip("nobody is put into it: it holds nobody")
        return None
    if not any(w.dev["occ"]) and w.D.free_slot(w.dev) is None:
        promised(r, w)
    slot = next((i for i, o in enumerate(w.dev["occ"]) if o), None)
    if slot is not None:
        n = sum(1 for o in w.dev["occ"] if o)
        her = w.women[w.dev["occ"][slot]]
        for _ in range(20):
            if her.n is not None:
                break
            w.ticks(10)
        r.ok(her.n is not None, "the founding put %d of %d into it; %s is in the world when the player comes" % (n, len(w.dev["occ"]), her.nid)
             if her.n is not None else "%s, put into it at the founding, is not in the world after 10 s beside it" % her.nid)
    if slot is None or w.women[w.dev["occ"][slot]].n is None:
        try:
            her = w.put("rested")
        except K.Refused as e:
            r.fail("%s: a rested woman of this world, by the Cantor" % e)
            return None
        w.ticks(20)
        slot = her.slot
        r.ok(her.held, "the founding left it empty; the Cantor puts a woman of this world into it" if her.held else "she was put in and is out again a second later")
        if not her.held:
            return her
    n, body = her.n, (w.dev.get("body") or [])
    if slot is not None and slot < len(body):
        off = math.dist(n.pos, body[slot][:3])
        r.ok(off <= 4.0, "she is where the machine holds her (%.2f m from her place's own point)" % off)
    snap = w.D.snap(n)
    pose = D.pose_of(w.k, slot)
    r.ok(isinstance(snap, dict) and snap.get("k") == pose and len(json.dumps(snap)) <= 2048,
         "the browsers are told how she is held: %s (%d bytes, pose %r, the machine's is %r)" % (
             (snap or {}).get("m"), len(json.dumps(snap)), (snap or {}).get("k"), pose))
    return her


def lives(r, w):
    """The panel open for LIVES real seconds of the session, its tabs and places looked at in turn."""
    p = w.window()
    ws, op = p.ws, p.msg
    if op is None or not isinstance(w.D.offers.get(id(p.conn)), P.Offer):
        r.fail("its panel does not open from its own stand %s (%s)" % (w.dev.get("stand"), [m.get("t") for m in ws.out][-3:]))
        return p.close()
    size = len(json.dumps(op, separators=(",", ":")))
    r.ok(size <= SPEC_MAX, "its panel opens from where a player stands (%d bytes, %d tabs)" % (size, len(p.tabs)) if size <= SPEC_MAX else
         "its panel's spec is %d bytes, over %d" % (size, SPEC_MAX))
    views = [(slot, tab) for tab in p.tabs for slot in ([i for i, o in enumerate(w.dev["occ"]) if o] or [None])]
    n = int(LIVES / 0.05)
    every = max(20, n // max(1, len(views)))
    looked = 0
    for i in range(0, n, every):
        slot, tab = views[(i // every) % len(views)]
        p.focus(slot, tab)
        looked += 1
        w.ticks(min(every, n - i))
        if ws.of("hdev_close"):
            break
    shut = ws.of("hdev_close")
    big = max([len(json.dumps(m, separators=(",", ":"))) for m in ws.of("hdev_open")])
    r.ok(not shut and id(p.conn) in w.D.panels, "it stays open %.0f real seconds, %d views of it looked at: %d live changes, %d bytes at most" % (
        LIVES, looked, len(ws.of("hdev_live")), big) if not shut else "its panel was closed under the player: %s" % shut[-1])
    r.ok(big <= SPEC_MAX, "no view of it is over %d bytes" % SPEC_MAX if big <= SPEC_MAX else "a view of it is %d bytes, over %d" % (big, SPEC_MAX))
    p.close()


def chore(r, w):
    """One of its chores: due, done by the hive's own, over."""
    specs = w.chores()
    ready = w.open_chores()
    own = type(w.k)
    order = sorted(specs, key=lambda j: (j not in ready, getattr(own, specs[j]["fn"], None) is getattr(D.Kind, specs[j]["fn"], None),
                                         j in ("regrow", "repair", "service"), j))
    tried = []
    for job in order:
        spec = specs[job]
        if job in ("regrow", "skin") or str(spec.get("claim") or "dev").startswith("hive"):
            continue
        fn = r.reach.get("chore:" + job)
        her = next((w.women[o] for o in w.dev["occ"] if o), None)
        if job not in w.open_chores():
            if fn is not None:
                for t in range(30):
                    if job in w.open_chores():
                        break
                    fn(w, her, float(t))
                    w.run(1.0)
            elif spec["when"] is not None:
                w.meet(spec["when"])
            elif job == "collect":
                for res, n in (r.f("tray") or {}).items():
                    w.tray(res, float(n))
        if job not in w.open_chores():
            tried.append("%s does not come due (%s)" % (job, "REACH" if fn is not None else spec["when"]))
            w.free(*{k.partition(":")[2].partition("@")[0] for k in w.holds}, "bank")
            continue
        w.stock_for(job)
        by = w.unit(spec["caste"][0])
        a = w.state()
        try:
            did = w.do(job, by=by)
        except NotImplementedError as e:
            tried.append("%s: %s" % (job, e))
            continue
        now = [c for c in w.diff(a)]
        over = job not in w.open_chores()
        w.free(*{k.partition(":")[2].partition("@")[0] for k in w.holds}, "bank")
        w.ticks(20)
        r.ok(did and over and bool(now), "a chore of its: %s, done by %s, over (%s)" % (job, "a %s of the hive" % spec["caste"][0] if by != "hive" else "the hive's unseen hand",
                                                                                      "; ".join(now[:2])) if did and over else
             "its chore %s: %s" % (job, "still open after it was done" if did else "refused to %s with everything it needs in the bank" % by))
        return
    r.skip("none of its chores could be brought about here: %s" % "; ".join(tried)) if tried else r.skip("it has no chore of its own to do")


def away(r, w, her):
    """The player goes, and she leaves the world with him, held; he comes back, and she is where she was."""
    spot, slot, dev = list(w.player.pos), her.slot, w.dev
    w.away()
    for _ in range(60):
        if her.n is None:
            break
        w.ticks(10)
    if her.n is not None:
        r.fail("the player %.0f m away for 30 s, and she is still in the world" % math.dist(w.player.pos, dev["a"]))
        w.go(spot)
        return
    w.run(AWAY, scale=5.0)                  # (a hive far from him beats every 20 clock seconds: the machine works on her there twice)
    was = her.held
    med = {k: v for k, v in her.med.items() if isinstance(v, float)}
    w.go(spot)
    for _ in range(60):
        if her.n is not None or not her.held:
            break
        w.ticks(10)
    w.ticks(20)
    if was and not her.held:
        r.ok(her.alive, "her session ended while the player was away: she is out of it, alive")
        return
    good = her.n is not None and her.alive and her.slot == slot and (her.ah or {}).get("dev") == dev["id"]
    odd = [k for k, v in med.items() if not math.isfinite(v)]
    r.ok(good and not odd, "the player leaves and she leaves the world with him; he comes back and she is in place %d still, held as before" % slot if good and not odd else
         "after the player came back: in the world %s, alive %s, place %s (was %d), her hold names %s%s" % (
             her.n is not None, her.alive, her.slot, slot, (her.ah or {}).get("dev"), "; not finite: %s" % odd if odd else ""))


def release(r, w, her):
    """Her release as the panel offers it, step by step, every lock answered."""
    dev, slot, hive = w.dev, her.slot, w.hive
    w.beside()
    freed = int((hive.get("stats") or {}).get("freed", 0))
    did, mark = {}, [None]

    def out():
        gone = her.nid not in dev["occ"]
        if not gone and her.n is not None:
            mark[0] = D.body_mark(her.n.body)
        return gone
    w._sequence(dev, None, slot, 60.0, out, did)
    steps = ", ".join("%s %s" % (v, "done" if d else d.code) for v, d in did.items()) or "no step of it was ever offered"
    if her.nid in dev["occ"]:
        r.fail("her release does not end: %s" % steps)
        return
    n = her.n
    worse = D.body_worse(mark[0], n.body) if n is not None and mark[0] is not None else []
    more = int((hive.get("stats") or {}).get("freed", 0)) - freed
    good = her.alive and not (her.rec or {}).get("ahold") and not worse and more >= 1
    r.ok(good, "she is freed on the panel (%s): out, alive, no worse than before the act that freed her, and the hive counts it" % steps if good else
         "freed (%s): alive %s, let go %s, worse in %s, the hive counts %d" % (steps, her.alive, not (her.rec or {}).get("ahold"), worse or "nothing", more))
    w.ticks(20)
    if n is not None and her.n is not None:
        ok = w.free_cell(her.n.pos)
        r.ok(ok, "she stands on free ground (%s)" % ", ".join("%.1f" % x for x in her.n.pos) if ok else "she stands in something solid, or over nothing, at %s" % (
            ["%.2f" % x for x in her.n.pos],))


# ====================================================================== all of it
@contextlib.contextmanager
def session(kinds, seed, say, keep=None):
    """One session with a small factory hive in it, these kinds live while it lasts; what a row not live yet lacks is said in
    .lacks[kind].  say(status, text): its own lines.  keep: Session's."""
    with contextlib.ExitStack() as st:
        lacks = {k: st.enter_context(K.as_live(k)) for k in kinds}
        for k in range(WORLDS):             # (a world so full of towns that no hive finds room in it is no fault of the kind's)
            real = Session(kinds, seed + k, say, keep)
            real.lacks = lacks
            leave = st.enter_context(contextlib.ExitStack())
            leave.callback(real.stop)
            random.seed(seed + k)
            real.start()
            if real.found("small", None) is not None:
                break
            say("skip", "in the world of seed %d a small factory hive finds room near none of its %d towns: the next one" % (seed + k, len(real.s.towns)))
            if k < WORLDS - 1:
                leave.close()
        else:
            say("FAIL", "none of %d worlds has room for a small factory hive" % WORLDS)
        yield real
        n = real.beats
        say("ok" if n else "skip", "the hive beat by its ledger all the while (beat2.run, %d beats)" % n if n else
            "the hive's beat was v1's (WP-30 has not wired beat2 into this tree): its lines, chores and growth stood still; seen here is what the "
            "framework, the panel and the kind do in a real world")
        say("ok", "the session: %.0f s, %.0f s of CPU" % (time.time() - real.t0, time.process_time()))


def enter(real, r):
    """The kind's machine in the session, for the Run r (its at: "W"): a Place, or None and a failed line."""
    r.at, r.lacks = "W", real.lacks[r.kind]
    ctx = K.Ctx(r.kind, r.seed, world=True, reach=r.reach)
    w = ctx.world = real.place(ctx)
    if w is None:
        r.fail("no hive of any size founded here has one")
    return w


def play(r, w):
    """scene(), whatever breaks in it a failed line."""
    try:
        scene(r, w)
    except Exception:
        tb = traceback.format_exc().strip().splitlines()
        r.fail("the scene broke: %s\n%s" % (tb[-1], "\n".join("         " + x for x in tb[-9:-1])))
