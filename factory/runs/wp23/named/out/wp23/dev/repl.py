"""One small world kept standing: every file cmd_N.py dropped into the folder argv[1] is run in it (names: T, x), its
output to cmd_N.out.  A file named stop ends it."""
import sys, os, time, traceback, contextlib, glob, importlib
sys.path[:0] = [os.getcwd(), os.getcwd() + "/tests"]
def main():
    d = sys.argv[1]; os.makedirs(d, exist_ok=True)
    for f in glob.glob(d + "/*"): os.remove(f)
    import test_hollow_castes2 as T
    def loop(x, seed, only=None):
        G = {"T": T, "x": x, "seed": seed}
        open(d + "/ready", "w").close()
        done = set()
        t_last = time.time()
        while not os.path.exists(d + "/stop") and time.time() - t_last < 1500:
            for f in sorted(glob.glob(d + "/cmd_*.py")):
                if f in done: continue
                done.add(f)
                with open(f[:-3] + ".out", "w", buffering=1) as o, contextlib.redirect_stdout(o), contextlib.redirect_stderr(o):
                    t0 = time.time()
                    try: exec(compile(open(f).read(), f, "exec"), G)
                    except BaseException: traceback.print_exc()
                    print("# done %.0f s" % (time.time() - t0))
                t_last = time.time()
            time.sleep(0.3)
    T.castes = loop
    T.main(["777", "--only", "C4"])
if __name__ == "__main__": main()
