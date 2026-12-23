"""U-E of the newest runner (fp/wp31r) on the first builders' kinds (their backup branches), loaded in memory over the preview:
which rows does "the row's number x its places" not fit?   v_ue_kinds.py yoke galvanic thorn ..."""
import sys, os, subprocess, time, types, importlib
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/economy")
import run_demo as R
REPO = "/home/user/sentient_npc_worldsim_xxx_medacurt"
WIP = {}
for line in subprocess.run(["git", "-C", REPO, "for-each-ref", "--format=%(refname)", "refs/remotes/origin"], capture_output=True, text=True).stdout.split():
    tail = line.rsplit("/", 1)[-1]
    if len(tail) > 3 and tail[0] == "d" and tail[1].isdigit() and tail[2] == "-" and not tail.endswith("-notes"):
        WIP[tail[3:]] = line
def show(ref, path):
    r = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (ref, path)], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None
from sentient.hollow import kindspec as KS, devices as D, economy as ECO
R.TE.register_standins(); R.TE.forget_standins(); R.install()
assert R.borrowed("kinds", "tests/kinds/__init__.py", "fp/wp31r", need="Ctx") is not None
T = R.borrowed("test_hollow_kind", "tests/test_hollow_kind.py", "fp/wp31r")
only = ("U-E",)
for key in sys.argv[1:]:
    ref = WIP[key]
    ks = types.ModuleType("sentient.hollow.kspec." + key); ks.__package__ = "sentient.hollow.kspec"; ks.__file__ = "wip/kspec/%s.py" % key
    exec(compile(show(ref, "sentient/hollow/kspec/%s.py" % key), key + " row", "exec"), ks.__dict__)
    import sentient.hollow.kspec as PK
    sys.modules[ks.__name__] = ks; setattr(PK, key, ks); row = ks.__dict__
    KS.SPECS.pop(key, None); D.KINDS.pop(key, None)
    rw = dict(row["ROW"], live=True); rw.pop("key")
    try:
        R.HS.standin_kind(key, **rw)
    except Exception as e:
        print("==", key, "row refused:", type(e).__name__, str(e)[:300]); continue
    name = "sentient.hollow.dev_" + key
    m = types.ModuleType(name); m.__package__ = "sentient.hollow"; m.__file__ = "wip/dev_%s.py" % key
    sys.modules[name] = m
    try:
        exec(compile(show(ref, "sentient/hollow/dev_%s.py" % key), "dev_%s.py" % key, "exec"), m.__dict__)
    except Exception as e:
        import traceback; print("==", key, "does not load over the preview:", type(e).__name__, str(e)[:160], traceback.format_exc().strip().splitlines()[-3:-1]); continue
    ECO._ROWS.clear(); R.A._PLANS.clear()
    pk = sys.modules["kinds"]
    if not hasattr(pk, "__path__"): pk.__path__ = []
    own = show(ref, "tests/kinds/%s.py" % key)
    if own:
        m2 = types.ModuleType("kinds." + key); m2.__package__ = "kinds"; m2.__file__ = "wip/kinds/%s.py" % key
        sys.modules["kinds." + key] = m2; setattr(pk, key, m2)
        try: exec(compile(own, "kinds/%s.py" % key, "exec"), m2.__dict__)
        except Exception as e: print("   its own checks do not load:", type(e).__name__, str(e)[:120])
    if os.environ.get("CALM") and "kinds." + key in sys.modules:     # (try: the kind's file says who its woman is: calm, graded)
        mod = sys.modules["kinds." + key]
        def woman(bed, her, t):
            her.pin(fear=0.0)
            her.med["grade"] = {g: 1.0 for g in KS.GRADES}
        mod.REACH = dict(getattr(mod, "REACH", None) or {}, woman=woman)
        print("   with REACH['woman']: fear 0, every grade 1.0")
    if os.environ.get("FIXRATES") and not hasattr(T, "_rates0"):     # (try: rates() looks for the whole machine's number, too)
        T._rates0 = T.rates
        def rates(r, want, setup=None):
            probe, mk, ea = T.full_of_fit(r, "probe"), r.f("makes") or {}, r.f("eats") or {}
            whole = lambda x: T.near(T.own_units(probe, x), 1.0, 0.02)
            return T._rates0(r, {x: float((mk if x in mk else ea).get(x, v)) if v and whole(x) else v for x, v in want.items()}, setup)
        T.rates = rates
        print("   with rates() looking for row x 1 where eco_units says 1")
    t0 = time.process_time()
    try:
        r = T.run_kind(key, only=only)
        print("== %s: %.1f s CPU" % (key, time.process_time() - t0), {s: sum(1 for x in r.out if x[0] == s) for s in ("ok", "FAIL", "skip")})
    except Exception as e:
        import traceback; traceback.print_exc(limit=3)
