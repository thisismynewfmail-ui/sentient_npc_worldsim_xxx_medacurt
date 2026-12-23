"""Probe 1: R2's ESC_HOLD when one of the Hollow is within 6 m (the -0.5 is taken off after the hold).
Run from the worktree root:  PYTHONDONTWRITEBYTECODE=1 python3 -B <this> """
import os, sys, random
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_minds2 as M2
import test_hollow_captive_mind as CMT
from sentient.hollow import captive_mind as CM
from sentient.ai import situation as SIT

def run(alien_d, b=0.95, fr=0.9, fear=0.5, courage=0.3, seed=777):
    H = M2.fresh_cm_world(seed)
    n = CMT.person(H, "esc", random.Random(3))
    n.d["taken"] = {"hive": "h1", "by": "a1", "t": H.now() - 3000, "how": "grab", "stage": "loose", "items": 0, "known": {}}
    n.pos = [503.5, 64.0, 503.5]
    n.stats["courage"] = courage
    n.mind.emotions["fear"] = fear
    SIT.state(n)["b"] = b
    SIT.state(n)["frantic"] = fr
    if alien_d is not None:
        n.percepts = [{"kind": "person", "id": "a9", "dist": alien_d, "hollow": "keeper", "name": "it"}]
    ctx = H.s.npcs
    ctx.is_night = lambda: False
    ctx.weather_here = lambda m: {}
    br = CMT.Brain(n)
    cur = CM.HollowEscape(mode="away")
    cur.gate, cur.tried = True, False
    br.current = cur
    out = []
    def add(score, cls, why, **kw):
        out.append([score, cls, why, kw])
    CM.candidates(br, ctx, n, out, add, None)
    mine = max([o[0] for o in out if o[1] is CM.HollowEscape and o[3].get("mode") == "away"] or [0.0])
    generic = 0.95 + b * 0.8 + fr * 0.4
    others = sorted([(round(o[0], 2), o[1].name) for o in out if o[1] is not CM.HollowEscape], reverse=True)[:3]
    rng = random.Random(seed)
    swaps = 0
    for i in range(5000):
        g = generic * rng.uniform(0.9, 1.1)
        h = mine * rng.uniform(0.9, 1.1)
        if g > h and g >= h + 0.25:
            swaps += 1
    return mine, generic, swaps, others

for ad in (None, 8.0, 5.0, 3.0):
    for b, fr in ((0.95, 0.9), (0.8, 0.5), (0.6, 0.2)):
        mine, generic, swaps, others = run(ad, b, fr)
        print("alien %-4s b %.2f fr %.2f: hers %.2f vs away-escape %.2f -> forced swaps %4d of 5000; best others %s"
              % (ad, b, fr, mine, generic, swaps, others))
