"""Random women, dials, acts, power, ichor, comings and goings; invariants each step.  usage: fuzz.py <tree> <seed> <runs>"""
import sys, random, math, json
T = sys.argv[1]; SEED = int(sys.argv[2]); N = int(sys.argv[3])
sys.path[:0] = [T, T + "/tests"]; sys.dont_write_bytecode = True
import kinds as K
from kinds import ECO, P, D, CM
bad = {}
def B(k, x): bad.setdefault(k, []).append(x)
for i in range(N):
    r = random.Random(SEED * 1000 + i); ctx = K.Ctx("spinneret", seed=SEED * 1000 + i)
    b = ctx.bed(); k = b.k; h = None; n = None
    log = []
    for step in range(60):
        if h is None or not h.held:
            if n is not None and n.alive is False: B("death", (i, step, log[-6:]))
            who = r.choice(["rested", "worst"]); out = r.random() < .3
            try: h = b.put(who, out=out)
            except AssertionError: h = None; b.run(5); continue
            log.append("put %s %s" % (who, out)); inw = not out; n = h.n if inw else None
        a = r.random()
        try:
            if a < .4:
                s = r.choice([1, 5, 20, 60]); log.append("go%s" % s)
                b.run(s, scale=r.choice([1, 1, 5])) if inw else b.far(s * 3, r.choice([1, 3, 20]))
            elif a < .7:
                v = r.choice(["spars", "brake", "rinse", "withdraw", "free", "snarl", "toggle", "bobbin", "dial"])
                arg = {"dial": ["clamp", round(r.uniform(.3, 1), 2)], "toggle": r.sample([0, 1, 2], 3)}.get(v)
                c0 = k.look(b.dev, 0)["circuit_ml"]; e0 = k.exposure(b.H, b.hive, b.dev, 0, h.n, h.sm)["plasma_ml"] if h.held else 0
                d = b.act(v, 0 if v in ("spars", "rinse", "withdraw", "free") else None, arg); log.append((v, d.ok))
                if h.held and k.exposure(b.H, b.hive, b.dev, 0, h.n, h.sm)["plasma_ml"] > e0 + .01: B("a verb raised exposure", (i, step, v))
            elif a < .8: b.bank(r.choice([0.2, .5, 1])); log.append("bank")
            elif a < .87: b.stock("ichor", r.choice([0, 1, 300]))
            elif a < .94:
                (b.leave if inw else b.come)(h); inw = not inw; log.append("in" if inw else "out"); n = h.n if inw else None
            else:
                for j in b.open_chores(): b.do(j); log.append(j)
        except AssertionError as e: B("assert", (i, step, str(e)[:100], log[-4:]))
        p = k.look(b.dev, 0)
        if not (0 <= p["circuit_ml"] <= 200.01): B("circuit", (i, step, p["circuit_ml"], log[-4:]))
        if h.held:
            m = h.med if inw else h.sm["med"]
            if not math.isfinite(m.get("plt", 0)) : B("nan", i)
            if inw and h.body.blood_loss > .4: B("loss", (i, step, h.body.blood_loss))
        json.dumps(b.dev["st"], allow_nan=False)
    if K.errors.counts(): B("errors", (i, dict(K.errors.counts()))); break
print(SEED, N, "runs; bad:", {k: (len(v), v[:3]) for k, v in bad.items()}, "GUARDED", {k: v for k, v in D.GUARDED.items()}, "MONOTONE", dict(D.MONOTONE))
