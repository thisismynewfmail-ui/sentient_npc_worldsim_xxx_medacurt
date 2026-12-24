"""Founding a v2 hive off the critical path (layout.md 17.4): the job that grows one over a few ticks.

A v2 hive's plan takes about a second to build, and its siting reads the plan (the extent, the rock over every hall), so
founding one is a job (FoundJob) the manager steps a few milliseconds a tick:

  pick      the hive's id, seed, doctrine and size; its plan's meta and cover map built in a worker (build_meta_job: the
            world's chunk pool when it is a process pool - pure, picklable work both ways; else a daemon thread) while
            the cheap siting loop (site.candidates2) runs in slices on the game thread;
  check     the best spots through the exact checks and the cover sweep (site.check2), in slices - for F6 "Hive here"
            the admin's own spot (site.here_reason2), refused with a word why;
  record    the hive record from the plan's meta (devices only for the kinds the game has), its stamp compiled in the
            worker (compile_job: the plan with its grid kept from the build when the same process does both, else built
            again there);
  grow      the record kept, the stamp published, the loaded chunks queued for stamping (stamp.Stamper.queue_loaded);
  people    its crew; then the prefill (a tick each).

found_hive() (manager.py) runs the same job to its end at once (tests, tools: inline, no worker).  A job that fails gives
back the hive id it took (when nobody has taken the next since) and keeps nothing of the hive.  The session keeps the
plan's meta alone (no grid, tiles or columns): what route.py, the records and the minds read.
"""
import collections
import concurrent.futures as cf
import random
import threading
import time

from ..core import errors
from ..core.pools import watch_parent
from ..core.rng import hash64
from . import DOCTRINES
from . import site as SITE

SIZES = ("small", "medium", "medium", "large")       # (the roll's odds, as v1's)
BUDGET = 0.004                                       # game-thread seconds a tick
WAIT_MAX = 0.025                                     # a tick's longest wait for the worker (only out of the tick's idle time)
DRIVEN_WAIT = 120.0                                  # a session ticked by its caller waits this long at most for the worker
TICK = 0.05                                          # (the session's tick: sim/session.py TICK)
HEAVY = ("grid", "tiles", "columns")                 # the plan's parts only the compile reads (never kept for the session)
_KEPT = collections.OrderedDict()                    # (seed, doctrine, size, grown) -> the plan with its grid, in this
_KEPT_N = 2                                          # process, from build_meta_job to compile_job (a worker's, or ours)
_KEPT_LOCK = threading.Lock()


def pool_of(H):
    """The Hollow's own worker process for founding (one, spawned on first use, retired with the session): only where the
    world makes its chunks in worker processes - a world in threads keeps this in threads too.  Not the chunk pool
    itself: there a hive's plan would wait behind every chunk the player's view has asked for."""
    w = getattr(getattr(H, "s", None), "world", None)
    if getattr(w, "pool_kind", None) != "process":
        return None
    pool = getattr(H, "found_pool", None)
    if pool is not None and not getattr(pool, "_broken", False) and not getattr(pool, "_shutdown_thread", False):
        return pool
    try:
        import multiprocessing
        pool = cf.ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"), initializer=watch_parent)
    except Exception:
        errors.report("the Hollow: a worker process for founding")
        pool = None
    H.found_pool = pool
    return pool


def warm():
    """(In the worker process: the generator's modules imported before the first plan is asked for.)"""
    from . import hive_gen2, stamp                   # noqa: F401
    return True


def prewarm(H):
    """Start the Hollow's worker process and load the generator in it while the roll waits (a world that will grow hives
    founds its first a few seconds sooner).  Once a session; nothing where the world keeps its work in threads."""
    if getattr(H, "warmed", False):
        return
    H.warmed = True
    if pool_of(H) is not None:
        try:
            submit(H, warm)
        except Exception:
            errors.report("the Hollow: warming its worker process")


_NO = object()


def driven(sess):
    """Is the session ticked by its caller - a test, a tool - rather than by its own real-time loop?  Its tick then runs
    on the caller's thread, never on the loop's (Session.thread; None: the loop never started).  Such a session has no
    tick to keep on time: founding waits for its worker and runs its slices to the end, a restore is waited for, the
    stamp queue is done in the tick - so a hive grows, and its chunks stand, in the same ticks however fast the worker
    and the machine are, and what follows in the world does not hang on them.  The game's own loop keeps every budget of
    layout.md 17.4 - also in the tick it is in when Session.stop() clears `running` from another thread (quitting: the
    rest of that tick must not wait on the worker holding the session's lock), which is why this is the thread's
    question and not `running`'s.  (A stand-in session without a loop thread: its `running` says.)"""
    th = getattr(sess, "thread", _NO)
    if th is _NO:
        return getattr(sess, "running", True) is False
    return th is None or threading.current_thread() is not th


def idle_wait(sess):
    """How long a job waiting on its worker may block the game thread this tick: the time the thread would idle anyway
    (the 50 ms tick less the game's own measured tick time, less a margin), at most WAIT_MAX - waiting, not working, so
    no tick runs late for it; a busy game waits not at all.  A driven session (driven()) waits for the worker."""
    if driven(sess):
        return DRIVEN_WAIT
    perf = getattr(sess, "perf", None) or {}
    try:
        ms = float(perf.get("tick_ms", 0.0) or 0.0)
    except (TypeError, ValueError):
        ms = 0.0
    return max(0.0, min(WAIT_MAX, TICK - ms / 1000.0 - 0.015))


def submit(H, fn, *args, process=True):
    """fn(*args) off the game thread: in the Hollow's worker process (pool_of: pure, picklable work both ways) when the
    world runs its chunks in processes, else in a daemon thread.  A Future; its .hollow_path says which ("process" or
    "thread": audit 3.4 - the thread is a fallback, never where a process pool's pickling would quietly be skipped)."""
    pool = pool_of(H) if process else None
    if pool is not None:
        try:
            fut = pool.submit(fn, *args)
            fut.hollow_path = "process"
            return fut
        except Exception:
            errors.report("the Hollow: founding work handed to its worker process")
    fut = cf.Future()
    fut.hollow_path = "thread"

    def run():
        if not fut.set_running_or_notify_cancel():
            return
        try:
            fut.set_result(fn(*args))
        except BaseException as e:            # (handed to whoever reads the result)
            fut.set_exception(e)
    threading.Thread(target=run, name="hollow-found", daemon=True).start()
    return fut


def _key(seed, doctrine, size, grown):
    return (int(seed), doctrine, size, tuple(tuple(g) if isinstance(g, (list, tuple)) else g for g in grown or ()))


def meta_of(plan):
    """The plan without its heavy parts (a new dict; the parts it shares with the plan are only read)."""
    m = {k: v for k, v in plan.items() if k not in HEAVY}
    for k in HEAVY:
        m[k] = None
    return m


def build_meta_job(seed, doctrine, size, grown=()):
    """The worker's half of founding, step 1 (pure; its arguments and its result pickle): the plan's meta and its cover
    map.  The plan itself, grid and all, is kept in this process for compile_job."""
    from . import hive_gen2 as G2
    plan = G2.build_hive2(int(seed), doctrine, size, grown=grown)
    cover = G2.cover_map(plan)
    with _KEPT_LOCK:
        _KEPT[_key(seed, doctrine, size, grown)] = plan
        while len(_KEPT) > _KEPT_N:
            _KEPT.popitem(last=False)
    return {"meta": meta_of(plan), "cover": cover}


def compile_job(hive_geom, seed, doctrine, size, grown=()):
    """The worker's half of founding, step 3 (pure): the hive's per-chunk writes (stamp.compile_hive2) for its geometry
    ({"id", "x", "y", "z", "rot", "devices": {id: None}, "tanks"}), from the plan build_meta_job kept in this process or
    one built again."""
    from . import hive_gen2 as G2
    from .stamp import compile_hive2
    with _KEPT_LOCK:
        plan = _KEPT.pop(_key(seed, doctrine, size, grown), None)
    if plan is None:
        plan = G2.build_hive2(int(seed), doctrine, size, grown=grown)
    return compile_hive2(hive_geom, plan)


def restore_job(hive_geom, seed, doctrine, size, grown=()):
    """A saved v2 hive's plan again, at load (layout.md 17.4; pure): its meta and its writes, built and compiled in one
    worker call."""
    from . import hive_gen2 as G2
    from .stamp import compile_hive2
    plan = G2.build_hive2(int(seed), doctrine, size, grown=grown)
    writes = compile_hive2(hive_geom, plan)
    return {"meta": meta_of(plan), "writes": writes}


def geom_of(hive):
    """What the compile needs of a hive's record (picklable): its place and turn, its devices' ids, its tanks."""
    g = {k: hive[k] for k in ("id", "x", "y", "z", "rot")}
    g["devices"] = {k: None for k in hive.get("devices") or {}}
    g["tanks"] = list(hive.get("tanks") or ())
    if hive.get("apron"):
        g["apron"] = 1
    return g


def build_for_found(seed, doctrine, size, grown=()):
    """(Tools and tests: the plan with its grid and its cover map, at once.)"""
    from . import hive_gen2 as G2
    plan = G2.build_hive2(int(seed), doctrine, size, grown=grown)
    return {"plan": plan, "cover": G2.cover_map(plan)}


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
        self.paths = []                                 # [(step, "process" | "thread" | "inline")]: where its work ran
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
                except (Exception, cf.CancelledError):
                    pass                                # (read again by the phase waiting on it: it fails the job)
        return self.hive

    def _wait(self):
        """The worker's result when it is ready (None: not yet); its failure raised here (the job fails)."""
        f = self.fut
        if f is None:
            return None
        if not f.done():
            w = idle_wait(self.s)
            if w > 0.0:
                cf.wait([f], timeout=w)                 # (the tick's idle time, spent waiting rather than sleeping)
            if not f.done():
                return None
        self.fut = None
        self.last_path = getattr(f, "hollow_path", None)
        if f.cancelled():
            raise RuntimeError("the worker's part of founding was cancelled")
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
        if isinstance(got, cf.Future) and got.done() and (got.cancelled() or got.exception() is not None):
            builds.pop(key, None)                       # (a build that failed, or was cancelled with its job: anew)
            got = None
        if got is not None:
            if isinstance(got, dict):
                self.built = got
            else:
                self.fut = got
            self.paths.append(("build", "kept:" + str(got.get("path") if isinstance(got, dict) else
                                                      getattr(got, "hollow_path", None))))
        elif self.sync:
            self.built = builds[key] = build_meta_job(self.seed, self.doctrine, self.size)
            self.built["path"] = "inline"
            self.paths.append(("build", "inline"))
        else:
            # (the Hollow's worker process where the world's chunks are made in processes: pure work, and so is its
            # result - the meta and the cover map)
            self.fut = builds[key] = submit(H, build_meta_job, self.seed, self.doctrine, self.size)
            self.paths.append(("build", self.fut.hollow_path))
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
            if isinstance(r, dict):
                r.setdefault("path", getattr(self, "last_path", None))     # (where it ran, for the next job that keeps it)
            self.built = r
            self.H.builds[self.key] = r
        self.plan = meta_of(self.built["meta"])          # (its own copy of the top level: the session's, once grown)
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
        geom = geom_of(self.hive)
        if self.sync:
            self.writes = compile_job(geom, self.seed, self.doctrine, self.size)
            self.paths.append(("compile", "inline"))
        else:
            self.fut = submit(self.H, compile_job, geom, self.seed, self.doctrine, self.size)
            self.paths.append(("compile", self.fut.hollow_path))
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
        H.plans[hive["id"]] = plan                      # (the meta alone: the grid stayed in the worker)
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
        if self.fut is not None and H.builds.get(getattr(self, "key", None)) is not self.fut:
            try:
                self.fut.cancel()                       # (a compile nobody will read; a build is left to finish for the
            except Exception:                           # next job with the same id: a town given up on, the next tried)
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
        log = getattr(self.H, "found_log", None)
        if isinstance(log, list):
            log.append({"hid": (self.hive or {}).get("id") or self.hid, "grew": self.hive is not None, "refused": self.refused,
                        "paths": list(self.paths), "trace": list(self.trace), "why": self.why})
            del log[:-64]                               # (a roll tries up to six towns a hive)
        if self.on_done is not None:
            try:
                self.on_done(self)
            except Exception:
                errors.report("the Hollow: after founding a hive")
