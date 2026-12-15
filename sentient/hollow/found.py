"""Founding a v2 hive off the critical path (layout.md 17.4): the job that grows one over a few ticks.

A v2 hive's plan takes about a second to build, and its siting reads the plan (the extent, the rock over every hall), so
founding one is a job (FoundJob) the manager steps a few milliseconds a tick:

  pick      the hive's id, seed, doctrine and size; its plan built in a worker thread while the cheap siting loop
            (site.candidates2) runs in slices on the game thread;
  check     the best spots through the exact checks and the cover sweep (site.check2), in slices - for F6 "Hive here"
            the admin's own spot (site.here_reason2), refused with a word why;
  record    the hive record from the plan (devices only for the kinds the game has), its stamp compiled in a thread;
  grow      the record kept, the stamp published, the loaded chunks queued for stamping (stamp.Stamper.queue_loaded);
  people    its crew; then the prefill (a tick each).

found_hive() (manager.py) runs the same job to its end at once (tests, tools).  A job that fails gives back the hive id
it took (when nobody has taken the next since) and keeps nothing of the hive.
"""
import concurrent.futures as cf
import random
import threading
import time

from ..core import errors
from ..core.rng import hash64
from . import DOCTRINES
from . import site as SITE

SIZES = ("small", "medium", "medium", "large")       # (the roll's odds, as v1's)
BUDGET = 0.004                                       # game-thread seconds a tick


def submit(sess, fn, *args, process=True):
    """fn(*args) off the game thread: in the world's chunk pool when it is a process pool (pure, picklable work: the
    plan), else in a daemon thread.  A Future."""
    w = getattr(sess, "world", None)
    pool = getattr(w, "pool", None)
    if process and pool is not None and getattr(w, "pool_kind", None) == "process":
        try:
            return pool.submit(fn, *args)
        except Exception:
            pass
    fut = cf.Future()

    def run():
        if not fut.set_running_or_notify_cancel():
            return
        try:
            fut.set_result(fn(*args))
        except BaseException as e:            # (handed to whoever reads the result)
            fut.set_exception(e)
    threading.Thread(target=run, name="hollow-found", daemon=True).start()
    return fut


def build_for_found(seed, doctrine, size, grown=()):
    """The plan (with its grid) and its cover map: the worker's half of founding (pure)."""
    from . import hive_gen2 as G2
    plan = G2.build_hive2(int(seed), doctrine, size, grown=grown)
    return {"plan": plan, "cover": G2.cover_map(plan)}


def compile_for(hive_geom, plan):
    from .stamp import compile_hive2
    return compile_hive2(hive_geom, plan)


class FoundJob:
    """One v2 hive being founded (beside `town`, or at `at` = (x, z): F6 "Hive here").  step() moves it on within a
    budget; run() takes it to the end at once.  When done: .hive (the record) or None, .refused (a site.REASONS key, for
    `at`), and on_done(job) is called."""

    def __init__(self, H, town, rng, doctrine=None, size=None, at=None, why="roll", gen=2, on_done=None):
        self.H = H
        self.s = H.s
        self.town = town
        self.rng = rng
        self.doctrine = doctrine
        self.size = size
        self.at = at
        self.why = why
        self.gen = int(gen)
        self.on_done = on_done
        self.sync = False
        self.phase = "pick"
        self.done = False
        self.hive = None
        self.refused = None
        self.hid = None
        self.fut = None
        self.built = None
        self.cands = []
        self.look = 1
        self.gen_it = None
        self.cand = None
        self.site = None
        self.writes = None
        self.t0 = time.time()
        self.trace = []                                 # [(phase, seconds since the job began)]
        self.stats = {}                                 # why spots were refused (the cheap loop's own: in candidates2's)

    # -- running -----------------------------------------------------------------------------------------------------
    def step(self, budget=BUDGET):
        t0 = time.perf_counter()
        try:
            while not self.done:
                ph = self.phase
                moved = getattr(self, "_" + ph)()
                if self.phase != ph:
                    self.trace.append((self.phase, round(time.time() - self.t0, 2)))
                if not moved:
                    break                               # (waiting on the worker, or the tick's share done)
                if time.perf_counter() - t0 >= budget:
                    break
        except Exception:
            errors.report("the Hollow: founding a hive")
            if not self.done:
                self._fail(None, "No hive could grow: something went wrong.")
        return self.done

    def run(self):
        self.sync = True
        while not self.done:
            self.step(budget=1e9)
            if not self.done and self.fut is not None:
                try:
                    self.fut.result()
                except Exception:
                    pass
        return self.hive

    def _wait(self):
        """The worker's result when it is ready (None: not yet)."""
        f = self.fut
        if f is None:
            return None
        if not f.done():
            return None
        self.fut = None
        return f.result()

    # -- phases (each returns True when it moved on, False when it waits) ----------------------------------------------
    def _pick(self):
        H, s = self.H, self.s
        self.hid = "h%d" % H.next_id["hive"]
        H.next_id["hive"] += 1                          # (taken now: the seed is the id's; given back if nothing grows)
        self.seed = int(hash64(s.seed, "hive", self.hid) % 2000000000)
        # its doctrine and size from its id (unless asked for): a town given up on and the next one tried find the same
        # plan already built (H.builds)
        hr = random.Random(hash64(s.seed, "hollow-hive", self.hid))
        self.doctrine = self.doctrine if self.doctrine in DOCTRINES else hr.choice(DOCTRINES)
        self.size = self.size if self.size in ("small", "medium", "large") else hr.choice(SIZES)
        from . import hive_gen2 as G2
        self.ext = G2.EXTENT_BOX[self.size]
        self.half = G2.half_of(self.size)
        key = (self.seed, self.doctrine, self.size)
        builds = H.builds
        got = builds.get(key)
        if got is not None:
            if isinstance(got, dict):
                self.built = got
            else:
                self.fut = got
        elif self.sync:
            self.built = builds[key] = build_for_found(self.seed, self.doctrine, self.size)
        else:
            # (a thread, not the chunk pool: there the build would wait behind every chunk the player's view has asked for)
            self.fut = builds[key] = submit(s, build_for_found, self.seed, self.doctrine, self.size, process=False)
        self.key = key
        if self.at is not None:
            self.phase = "plan"
            return True
        self.gen_it = self._candidates(1)
        self.phase = "cands"
        return True

    def _candidates(self, look):
        s = self.s
        p = s.player
        avoid = (p.pos[0], p.pos[2], 160.0) if self.why != "admin" else None
        hives = list(self.H.hives.values())
        if look == 1:
            return SITE.candidates2(s, self.town, self.rng, self.ext, self.half, hives=hives, avoid=avoid)
        return SITE.candidates2(s, self.town, self.rng, self.ext, self.half, hives=hives, avoid=avoid,
                                near_min=SITE.NEAR_MIN * 0.8, near_max=SITE.NEAR_MAX * 1.6, slope=13, town_pad=0.7)

    def _cands(self):
        try:
            next(self.gen_it)
            return True
        except StopIteration as e:
            found = list(e.value or ())
        self.gen_it = None
        # the exact feature checks need only the extent: the size's box (it holds every plan's) - so a town with no spot
        # is given up on without waiting for the plan
        hives = list(self.H.hives.values())
        self.cands = []
        for c in found:
            why = SITE.features_reason(self.s, c["x"], c["z"], c["rot"], self.ext, hives)
            if why is None:
                self.cands.append(c)
            else:
                self.stats[why] = self.stats.get(why, 0) + 1
        if not self.cands:
            if self.look == 1:
                self.look = 2
                self.gen_it = self._candidates(2)
                return True
            return self._fail(None, "No place for a hive near %s." % ((self.town or {}).get("name") or "here"))
        self.phase = "plan"
        return True

    def _plan(self):
        if self.built is None:
            r = self._wait()
            if r is None:
                return False
            self.built = r
            self.H.builds[self.key] = r
        self.plan = self.built["plan"]
        self.cover = self.built["cover"]
        self.ext_real = self.plan["extent"]
        if self.at is not None:
            self._here_start()
            self.phase = "here"
        else:
            self.phase = "check"
        return True

    def _check(self):
        if self.gen_it is None:
            if not self.cands:
                if self.look == 1:
                    self.look = 2
                    self.gen_it = self._candidates(2)
                    self.phase = "cands"
                    return True
                return self._fail(None, "No place for a hive near %s." % ((self.town or {}).get("name") or "here"))
            self.cand = self.cands.pop(0)
            self.gen_it = SITE.check2(self.s, self.cand, self.ext_real, self.cover, hives=list(self.H.hives.values()))
        try:
            next(self.gen_it)
            return True
        except StopIteration as e:
            why = e.value
        self.gen_it = None
        if why is None:
            c = self.cand
            self.site = {"x": c["x"], "z": c["z"], "y": c["y"], "rot": c["rot"], "hidden": c["hidden"], "d": c["d"]}
            self.phase = "record"
        else:
            self.stats[why] = self.stats.get(why, 0) + 1
        return True

    def _here_start(self):
        s = self.s
        x, z = int(self.at[0]), int(self.at[1])
        try:
            from ..ai import routes as R
            y = int(round(R.landmap(s.wm).column(x, z)[0]))
        except Exception:
            y = 64
        r0 = self.rng.randrange(4)
        self.rots = [(r0 + k) & 3 for k in range(4)]       # (a random turn first; the others if it will not do)
        self.whys = []
        self.site = {"x": x, "z": z, "y": y, "rot": self.rots.pop(0), "hidden": False, "d": 0.0}
        self.gen_it = SITE.here_reason2(s, x, z, y, self.site["rot"], self.ext_real, self.cover, list(self.H.hives.values()))

    def _here(self):
        try:
            next(self.gen_it)
            return True
        except StopIteration as e:
            why = e.value
        self.gen_it = None
        if why:
            self.whys.append(why)
            if why != "height" and self.rots:
                st = self.site
                st["rot"] = self.rots.pop(0)
                self.gen_it = SITE.here_reason2(self.s, st["x"], st["z"], st["y"], st["rot"], self.ext_real, self.cover,
                                                list(self.H.hives.values()))
                return True
            why = self.whys[0]
            x, z = self.site["x"], self.site["z"]
            return self._fail(why, "No hive could grow at %d, %d: %s." % (x, z, SITE.REASONS.get(why, why)))
        self.phase = "record"
        return True

    def _record(self):
        H = self.H
        self.hive = H._new_record(self.hid, self.seed, self.doctrine, self.size, self.site, self.town, self.why, self.gen)
        H._make_record(self.hive, self.plan, self.gen)
        geom = {k: self.hive[k] for k in ("id", "x", "y", "z", "rot")}
        geom["devices"] = {k: None for k in self.hive["devices"]}
        geom["tanks"] = list(self.hive.get("tanks") or ())
        if self.sync:
            self.writes = compile_for(geom, self.plan)
        else:
            self.fut = submit(self.s, compile_for, geom, self.plan, process=False)
        self.phase = "compiled"
        return True

    def _compiled(self):
        if self.writes is None:
            r = self._wait()
            if r is None:
                return False
            self.writes = r
        self.phase = "grow"
        return True

    def _grow(self):
        H = self.H
        hive, plan = self.hive, self.plan
        if H.hives.get(hive["id"]) is not None:
            return self._fail(None, "No hive could grow: its name was taken.")
        H.builds.pop(self.key, None)
        plan["grid"] = None                             # (the session keeps the meta alone: stamp.compile_hive2 is done)
        plan["tiles"] = None
        plan["columns"] = None
        H.plans[hive["id"]] = plan
        H.hives[hive["id"]] = hive
        H.devices.index_hive(hive)
        H.stamper.publish(hive["id"], self.writes)
        hive["chunks"] = [list(k) for k in sorted(self.writes.keys())]
        if self.sync and self.at is not None:
            H.stamper.stamp_loaded(list(self.writes.keys()))
        else:
            H.stamper.queue_loaded(list(self.writes.keys()))     # (nearest the player first, a few chunks a tick)
        self.phase = "people"
        return False                                    # (its people next tick)

    def _people(self):
        self.H._people(self.hive, self.rng, self.town)
        self.phase = "prefill"
        return False                                    # (the prefill next tick)

    def _prefill(self):
        H, hive, town = self.H, self.hive, self.town
        H._prefill(hive, self.rng, town)
        H.log("%s grew beside %s." % (H.cap(hive["name"]), town.get("name") if town else "the wilds"), hive["id"])
        H.broadcast_hives()
        self.done = True
        self.phase = "done"
        self._finish()
        return False

    # -- ends ---------------------------------------------------------------------------------------------------------
    def _fail(self, reason, text):
        H = self.H
        if self.hid is not None and H.next_id.get("hive") == int(self.hid[1:]) + 1 and self.hid not in H.hives:
            H.next_id["hive"] -= 1                      # (nobody took the next id since: the id is given back)
        self.hive = None
        self.refused = reason
        if self.at is not None:
            H.refused = reason
        if self.fut is not None:
            try:
                self.fut.cancel()
            except Exception:
                pass
        self.fut = None
        self.built = None
        if text:
            H.log(text)
        self.done = True
        self.phase = "done"
        self._finish()
        return False

    def _finish(self):
        if self.on_done is not None:
            try:
                self.on_done(self)
            except Exception:
                errors.report("the Hollow: after founding a hive")
