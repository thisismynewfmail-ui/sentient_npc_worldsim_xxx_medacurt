import sys, random
sys.path[:0] = ["tests", "."]
import test_hollow_kind as T
from kinds import _broken, _world as W, D
import kinds as K
log = []
def nan(H, hive, dev, slot, nid, sm, dtc, now):
    log.append((round(now, 1), dtc)); sm.setdefault("med", {}).update({k: float("nan") for k in ("plasma","bone","hush","strain","hoarse","tone")})
def main():
    with W.session(["loom"], 4242, lambda s, t: print(s, t), sys.argv[1]) as real:
        with T.broken_copy("loom", {"methods": _broken.bg(nan)}):
            r = T.Run("loom", 4242, False)
            random.seed(4242)
            w = W.enter(real, r)
            her = w.put("rested") if not any(w.dev["occ"]) else w.women[next(o for o in w.dev["occ"] if o)]
            w.beside(); w.ticks(20)
            spot = list(w.player.pos)
            w.away()
            for i in range(60):
                if her.n is None: break
                w.ticks(10)
            print("away", w.now, her.n, w.hive.get("last"), log)
            for i in range(8):
                w.run(10, scale=5.0); print(round(w.now, 1), her.held, her.sm.get("med"), log)
if __name__=='__main__': main()
