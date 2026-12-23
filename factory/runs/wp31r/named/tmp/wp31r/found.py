import sys, random, collections
sys.path[:0] = ["tests", "."]
from kinds import _world as W
from sentient.hollow import found as FN
def main():
    seed = int(sys.argv[2])
    tot = collections.Counter(); res = collections.Counter()
    fail = FN.FoundJob._fail
    def f(self, *a, **k):
        tot.update(self.stats); res[str(a)[:60]] += 1
        return fail(self, *a, **k)
    FN.FoundJob._fail = f
    real = W.Session([], seed, lambda s, t: print(s, t), sys.argv[1]); random.seed(seed); real.start()
    print("size of world", real.s.wm.size, "towns", len(real.s.towns))
    for size in ("small", "large"):
        tot.clear(); h = real.found(size, None); print(size, h and h["name"], dict(tot), len(res))
    real.stop()
if __name__ == "__main__": main()
