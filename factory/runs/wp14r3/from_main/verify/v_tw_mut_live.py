"""wp14r3-v: the mutation proofs in ONE world: the suite's own sec_birth_clear (tests/test_hollow_town_watch.py, unchanged)
run again and again, each time with one of the package's guards taken out of NPCManager at run time - as the mutated trees
in out/wp14r3-v/mut do it in the source - and the unmodified code before and after as the control.
  VM2  the five-second look queues a due birth wherever she stands          (birth_waits says no to _update_npc_inner)
  VM3  no hold at the queue                                                 (_birth_held always False)
  VM4  the child always at her mother's place                               (clear_of_hives says yes to _birth)
  VM5  the pad not counted at all                                           (hive_or_pad with pad 0)
  VM6  the pad not counted for the child's place only
  VM7  the hold at the queue loses her pregnancy instead of putting it back
Run from the branch's root: hrun wp14r3-v heavy 1500 <this file> [seed]"""
import importlib.util
import os
import shutil
import sys
import tempfile
import time
import traceback

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
spec = importlib.util.spec_from_file_location("ttw", os.path.join(ROOT, "tests", "test_hollow_town_watch.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
X, check, ticks, load_around = T.X, T.check, T.ticks, T.load_around


def patches():
    import sentient.sim.npcs as NM
    cls = NM.NPCManager
    waits, held, clear, hop = cls.birth_waits, cls._birth_held, cls.clear_of_hives, cls.hive_or_pad

    def restore():
        cls.birth_waits, cls._birth_held, cls.clear_of_hives, cls.hive_or_pad = waits, held, clear, hop

    def caller(k=2):
        return sys._getframe(k).f_code.co_name

    def vm2():
        cls.birth_waits = lambda self, n: False if caller() == "_update_npc_inner" else waits(self, n)

    def vm3():
        cls._birth_held = lambda self, ev: False

    def vm4():
        cls.clear_of_hives = lambda self, pos: True if caller() == "_birth" else clear(self, pos)

    def vm5():
        cls.hive_or_pad = lambda self, pos: NM.HROUTE.minor_hive(self.s.hollow, pos, pad=0.0)

    def vm6():
        cls.clear_of_hives = lambda self, pos: (NM.HROUTE.minor_hive(self.s.hollow, pos, pad=0.0) is None
                                                if caller() == "_birth" else clear(self, pos))

    def vm7():
        def lose(self, ev):
            r = held(self, ev)
            if r:
                self.active[ev["mother"]].body.pregnant = None
            return r
        cls._birth_held = lose
    return restore, [("control (the branch as it is)", None, 0), ("VM2 the look queues anywhere", vm2, 1),
                     ("VM3 no hold at the queue", vm3, 1), ("VM4 the child at her mother's place anywhere", vm4, 1),
                     ("VM5 the pad not counted", vm5, 1), ("VM6 the pad not counted for the child's place", vm6, None),
                     ("VM7 the hold loses her pregnancy", vm7, 1), ("control again", None, 0)]


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    seed = int(args[0]) if args else 777
    from sentient.app import App
    from sentient.core import errors
    from sentient.persist import writer
    errors.reset()
    data = tempfile.mkdtemp(prefix="v_mutlive_")
    t0 = time.time()
    app, bad = None, []
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, d = app.new_world({"name": "Mut", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "always"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a world"):
            return 1
        s = app.session
        s.stop()
        ws = T.FakeWS()
        conn = app.connect(ws)
        s._handle(conn, {"t": "join", "mature": True})
        X.app, X.s, X.ws, X.conn, X.H = app, s, ws, conn, s.hollow
        X.W = s.hollow.watch
        load_around(s.world, s.player.pos[0], s.player.pos[2], 5)
        s.player.body.immortal = True
        for i in range(800):
            s._tick(0.05)
            if X.H.rolled and not getattr(X.H, "_found_q", None) and i > 60:
                break
        T.set_hour(10.0)
        ticks(100)
        # (grown women only for the part: the suite's own choice of mother is another finding)
        real_folk = T.young_folk
        T.young_folk = lambda n, exclude=(): [o for o in real_folk(400, exclude) if o.sex != "f" or 18.5 <= o.age <= 45.0][:n]
        restore, runs = patches()
        for name, patch, want in runs:
            print("== " + name, flush=True)
            n0 = len(T.FAILS)
            try:
                if patch is not None:
                    patch()
                T.sec_birth_clear()
            except Exception:
                traceback.print_exc()
                T.FAILS.append("%s: ran to the end" % name)
            finally:
                restore()
            red = T.FAILS[n0:]
            del T.FAILS[n0:]
            verdict = "RED x%d" % len(red) if red else "GREEN"
            good = want is None or bool(red) == bool(want)
            if not good:
                bad.append("%s: %s" % (name, verdict))
            print("   => %s: %s%s" % (name, verdict, "" if good else "   <-- NOT AS EXPECTED"), flush=True)
            ticks(40)
        print("   errors in the game loop: %s" % (errors.counts(),))
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)
    print("%s in %.0fs" % ("ALL AS EXPECTED" if not bad else "NOT AS EXPECTED: %s" % bad, time.time() - t0))
    return 1 if bad else 0


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
