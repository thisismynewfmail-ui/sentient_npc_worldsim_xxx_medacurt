"""Retiring worker pools without hanging.

``ProcessPoolExecutor.shutdown()`` can block - on its own internal locks, or waiting for a worker that is
busy (or stuck) - and at interpreter exit Python joins the executor's manager thread, so one stuck worker
can keep the whole game from closing.  Pools here are only ever thrown away (their results are no longer
wanted), so ``retire()`` does the shutdown on a background thread and terminates any worker process that
has not gone a few seconds later.  The caller never waits.

``watch_parent()`` is every pool's initializer: a worker waits for work for ever, so when the game was killed, crashed or
was closed the hard way its workers stayed behind on the machine, several of them each time.  And it has every worker
``stand_back()``: the game's own steps and the picture come first.
"""
import os
import sys
import threading
import time


def stand_back():
    """In a worker process: take only what time the game and the browser leave.

    The land ahead, the far-off towns and what goes on in them are worked out here, several processes at once, while
    somebody plays.  As equals they took turns with the game's loop and with the browser whenever the machine had its
    hands full: every so often a few seconds of stutter, and then it was smooth again."""
    try:
        if os.name == "nt":
            import ctypes
            k = ctypes.WinDLL("kernel32")
            k.GetCurrentProcess.restype = ctypes.c_void_p
            k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
            k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)        # (below normal)
        else:
            os.nice(10)
    except Exception:
        return
    if sys.platform.startswith("linux"):
        # (Linux weighs whole sessions against each other, and only within its own is a nice process nicer: one of its own)
        try:
            os.setsid()
            with open("/proc/self/autogroup", "w") as f:
                f.write("10")
        except OSError:
            pass


def watch_parent():
    """In a worker process: stand back, and go when the game that started it is gone."""
    stand_back()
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
