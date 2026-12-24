"""Point 10 of the coordinator's notes, harder than the kind's own `never_more`: not one act a visit but CHAINS of one to six acts of the
player's, any verb with any argument, at random moments of a visit, in every state - against a twin of the same visit nobody touched.
Beside the woman's cost (plasma, hb, the ml out of her, her time under the lines and in the bed, the ache, barred) the hive's hands work
in both (tonic, cut, restart).  Run from the worktree: python3 -B chains.py [chains a state] [seed]"""
import os
import random
import sys

sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests")]
import kinds as K                                           # noqa: E402
from kinds import bloom as T                                # noqa: E402
from sentient.hollow import dev_bloom as B, kindspec as KS   # noqa: E402

N, SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 12, int(sys.argv[2]) if len(sys.argv) > 2 else 1
SLACK = {"plasma": 5e-4, "hb": 1e-4, "out": 2.0, "lines": 1, "stay": 1, "ache": 2e-3, "bar": 0, "tonic": 0, "cycles": 0}
VERBS = [v for v in sorted(KS.SPECS["bloom"]["verbs"]) if v != "dial"]


def ctx_of():
    for name in ("Ctx", "Context"):
        if hasattr(K, name):
            return getattr(K, name)("bloom", SEED)
    raise SystemExit("no ctx class: " + ", ".join(n for n in dir(K) if n[0].isupper()))


def scene(ctx, state):
    what, who, fl, setup, at = state
    bed = ctx.bed(mind=False)
    if fl:
        bed.dev["proc"] = {"fl": list(fl)}
        bed.k.work(bed.H, bed.hive, bed.dev, 0.1, bed.now)
    her = bed.woman("rested")
    her.med["mob"] = {"donor": T.ready(bed), "barred": dict(T.ready(bed), bar=True), "resting": {"t": None, "n": 1, "last": bed.now - T.DAY, "bar": False},
                      "new": {"t": None, "n": 0, "last": None, "bar": False}}[who]
    if setup == "short":
        bed.dev["sat"] = {"ichor": 0.5}
    bed.put(her)
    T.rec(bed)["rib"] = 1e9
    if callable(setup):
        setup(bed, her)
    bed.run(at, every=1.0)
    return bed, her


def visit(ctx, state, plan):
    """(what it cost her, which acts were really done)."""
    bed, her = scene(ctx, state)
    lines = stay = 0
    ache, done, out = 0.0, [], 0.0
    for i in range(54):
        for verb, arg in plan.get(i, ()):
            got = bed.act(verb, 0 if verb in ("ease", "cancel", "ret", "withdraw", "free") else None, arg)
            if got.ok:
                done.append((i, verb, arg))
                if verb == "ease":
                    her.pin(tense=0.0)
        bed.run(5, every=5.0)
        for job in ("restart", "cut", "tonic"):
            if i % 4 == 3 and job in bed.open_chores():
                bed.do(job)
        here = her.held and her.nid in bed.dev["occ"]
        lines += bool(here and T.rec(bed)["lines"])
        stay += bool(here and bed.now < her.ah.get("end_t", 1e18))
        out = max(out, T.rec(bed)["ml"] if here else 0.0)
        ache = max(ache, her.body.parts["back"]["pain"]) if i > 5 else ache
    m = her.med["mob"] or {}
    return {"plasma": her.med.get("plasma", 0.0), "hb": her.med.get("hb", 0.0), "out": out, "lines": lines, "stay": stay, "ache": ache, "bar": bool(m.get("bar")),
            "tonic": state[1] == "new" and m.get("t") is not None, "cycles": int(m.get("n") or 0)}, done


def main():
    rng, runs, acts, seen, bad = random.Random(SEED), 0, 0, set(), []
    for state in T.STATES:
        ctx = ctx_of()
        base, _ = visit(ctx, state, {})
        worst = 0.0
        for _ in range(N):
            plan = {}
            for _k in range(rng.randint(1, 6)):
                v = rng.choice(VERBS + ["dial", "flask", "wither", "chill", "ease"])
                a = ["clamp", rng.choice((0.3, 0.5, 0.8, 1.0, 5.0))] if v == "dial" else rng.randrange(B.FLASKS) if v in ("flask", "wither") else None
                plan.setdefault(rng.choice((0, 1, rng.randrange(12), rng.randrange(44))), []).append((v, a))
            cost, done = visit(ctx, state, plan)
            runs, acts = runs + 1, acts + len(done)
            seen |= {d[1] for d in done}
            worst = max(worst, cost["plasma"] - base["plasma"])
            # (a cycle that is cancelled is one of her three used up: it can only lower what is taken from her later)
            more = ["%s %.4g, untouched %.4g" % (k, cost[k], base[k]) for k in SLACK if k != "cycles" and cost[k] > base[k] + SLACK[k]]
            if more:
                bad.append((state[0], done, more))
        print("%-52s untouched: plasma %.4f; the most any chain added: %+.4f" % (state[0], base["plasma"], worst))
    for b in bad:
        print("FAIL", b)
    print("%d chains, %d acts done, verbs seen: %s; %d cost her more" % (runs, acts, ", ".join(sorted(seen)), len(bad)))
    return 1 if bad else 0


sys.exit(main())
