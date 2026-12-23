"""Scratch: the walk in which a body died of hyperthermia in the demo - which step, from what temperature, in what env."""
import collections, os, sys
TREE = os.getcwd()
DEMO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "demo", "panel")
sys.path[:0] = [TREE, os.path.join(TREE, "tests"), DEMO]
sys.dont_write_bytecode = True
ARGS = sys.argv[1:]
sys.argv = sys.argv[:1]
import gate as G
from gate import P, FZ, DV, errors
from sentient.life import body as BD
k = G.load()
KIND = ARGS[0] if ARGS else "demo"
tick0 = BD.Body.tick
seen = collections.Counter()

def tick(self, dt, env, *a, **kw):
    before = dict(temp=round(self.temp, 3), toxin=round(self.toxin, 3), infection=getattr(self, "infection", None), blood=round(self.blood_loss, 3), hunger=round(self.hunger, 2),
                  thirst=round(self.thirst, 2), alive=self.alive, cons=round(self.consciousness, 3))
    evs = tick0(self, dt, env, *a, **kw)
    if "death" in (evs or ()) or (before["alive"] and not self.alive):
        seen["death"] += 1
        if seen["death"] <= 3:
            print("DEATH: step %.2f clock s, env %s" % (dt, {x: env[x] for x in env if not isinstance(env[x], (dict, list))}))
            print("   before", before)
            print("   after ", dict(temp=round(self.temp, 3), cause=self.cause_of_death, infection=getattr(self, "infection", None), effects=getattr(self, "effects", None)))
            print("   parts ", {p: {x: v for x, v in q.items() if v} for p, q in self.parts.items() if q.get("infection") or q.get("infect") or q.get("bleed") or q.get("frac")})
    return evs
BD.Body.tick = tick
base = FZ.run_seed(KIND)
N = int(ARGS[1]) if len(ARGS) > 1 else 30
for i in range(N):
    n0 = seen["death"]
    bad = FZ.walk(KIND, base + i, FZ.STEPS, collections.Counter())
    if seen["death"] > n0:
        print("walk", i, "seed", base + i, "deaths", seen["death"] - n0, bad[:2])
print("deaths", seen["death"], "kind", KIND, "warmth", k.warmth, "exertion", k.exertion)
