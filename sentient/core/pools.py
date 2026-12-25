"""Retiring worker pools without hanging.

``ProcessPoolExecutor.shutdown()`` can block - on its own internal locks, or waiting for a worker that is
busy (or stuck) - and at interpreter exit Python joins the executor's manager thread, so one stuck worker
can keep the whole game from closing.  Pools here are only ever thrown away (their results are no longer
wanted), so ``retire()`` does the shutdown on a background thread and terminates any worker process that
has not gone a few seconds later.  The caller never waits.

``watch_parent()`` is every pool's initializer: a worker waits for work for ever, so when the game was killed, crashed or
was closed the hard way its workers stayed behind on the machine, several of them each time.  And it has every worker
``stand_back()``: the game's own steps and the picture come first.  (``watch_from_afar()``: a pool whose work can wait.)
"""
import os
import sys
import threading
import time


def stand_back(by=5):
    """In a worker process: let the game and the browser go first.

    The land ahead, the far-off towns and what goes on in them are worked out here, several processes at once, while
    somebody plays.  As equals they took turns with the game's loop and with the browser whenever the machine had its
    hands full: every so often a few seconds of stutter, and then it was smooth again.
    by: 10 for what can wait (what goes on far away: only what time is left over); 5 for what somebody may be walking
    toward - a little behind the others, never last: a language model that has all the processors to itself must not
    keep the land from being made (and on Windows, where whoever ranks lower waits until nobody else wants to, not
    behind them at all)."""
    try:
        if os.name == "nt":
            _windows(by >= 10)
        else:
            os.nice(by)
    except Exception:
        return
    if sys.platform.startswith("linux"):
        # (Linux weighs whole sessions against each other, and only within its own is a nice process nicer: one of its own)
        try:
            os.setsid()
            with open("/proc/self/autogroup", "w") as f:
                f.write(str(by))
        except OSError:
            pass


def _windows(low):
    import ctypes
    k = ctypes.WinDLL("kernel32")
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
    k.SetPriorityClass(k.GetCurrentProcess(), 0x4000 if low else 0x20)        # (below normal; normal)


class unhurried:
    """with unhurried(): a job nobody is waiting for, in a process that also does others (Windows, where a process may go back to
    its place in the row afterwards; elsewhere it keeps the one it has)."""

    def __enter__(self):
        self.on = os.name == "nt"
        if self.on:
            try:
                _windows(True)
            except Exception:
                self.on = False

    def __exit__(self, *a):
        if self.on:
            try:
                _windows(False)
            except Exception:
                pass


def watch_from_afar():
    """watch_parent, for the processes that see to what goes on far away."""
    stand_back(10)
    _watch()


def watch_parent():
    """In a worker process: a little behind the game, and go when the game that started it is gone."""
    stand_back(5)
    _watch()


def _watch():
    try:
        import multiprocessing
        from multiprocessing.connection import wait
        parent = multiprocessing.parent_process()
        if parent is None:
            return
    except Exception:
        return

    def work():
        try:
            wait([parent.sentinel])
        except Exception:
            return
        os._exit(0)

    threading.Thread(target=work, name="parent-watch", daemon=True).start()


def retire(pool, kill_after=3.0):
    if pool is None:
        return

    def work():
        procs = []
        try:
            procs = list((getattr(pool, "_processes", None) or {}).values())
        except Exception:
            procs = []
        try:
            pool.shutdown(wait=False, cancel_futures=True)
        except TypeError:
            try:
                pool.shutdown(wait=False)
            except Exception:
                pass
        except Exception:
            pass
        deadline = time.time() + kill_after
        for p in procs:
            try:
                p.join(max(0.05, deadline - time.time()))
            except Exception:
                pass
        for p in procs:
            try:
                if p.is_alive():
                    p.terminate()
            except Exception:
                pass

    threading.Thread(target=work, name="pool-retire", daemon=True).start()
