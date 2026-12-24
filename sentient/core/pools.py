"""Retiring worker pools without hanging.

``ProcessPoolExecutor.shutdown()`` can block - on its own internal locks, or waiting for a worker that is
busy (or stuck) - and at interpreter exit Python joins the executor's manager thread, so one stuck worker
can keep the whole game from closing.  Pools here are only ever thrown away (their results are no longer
wanted), so ``retire()`` does the shutdown on a background thread and terminates any worker process that
has not gone a few seconds later.  The caller never waits.

``watch_parent()`` is every pool's initializer: a worker waits for work for ever, so when the game was killed, crashed or
was closed the hard way its workers stayed behind on the machine, several of them each time.
"""
import os
import threading
import time


def watch_parent():
    """In a worker process: go when the game that started it is gone."""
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
