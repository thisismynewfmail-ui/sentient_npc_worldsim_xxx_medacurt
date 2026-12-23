"""Each trap of section 4 shown on the demo (a changed copy of it) or a v1 kind."""
import sys, json, random, io, contextlib
sys.path.insert(0, "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/server")
import mount as M
from mount import CM, D, ECO, HS, KS, P, errors, BG
mod = M.mount(); KEY = "demo"; base = D.KINDS[KEY]
random.seed(3)

def quiet(fn):
    e = io.StringIO()
    with contextlib.redirect_stderr(e), contextlib.redirect_stdout(e):
        r = fn()
    return r, e.getvalue()

def swap(**methods):
    D.KINDS[KEY] = type("Demo", (type(base),), methods)()

def putin(**kw):
    H, hive, dev = M.stand(**kw); n = M.person(H, "w", seed=3); assert H.devices.put(n, dev["id"]) is None
    return H, hive, dev, n

print("== T1 the blood clock of a woman let out by record: does her body ever get it?")
H, hive, dev, n = putin(); M.ticks(H, 1.4, 20.0)
print("  loop", dev["proc"]["loop"][0], "body short by", round(n.body.blood_max - n.body.blood, 1)); n.body.blood = .9 * n.body.blood_max
H.s.tick_n += 1; M.ticks(H, 1.2, 1.0); b_leave = n.body.blood
M.leave(H, n); H.s.clock.t += 5; H.devices.work(hive, 5.0, H.now()); sm = H.s.npcs.index["w"]
l0 = mod.blood_now(sm["med"], H.now()); H.devices.release_record("w", "freed", by="p"); l1 = mod.blood_now(sm["med"], H.now())
w = M.come(H, "w"); print("  clock %.4f -> %.4f at the release; body on return %.1f ml, on leaving %.1f ml: the clock never reached it" % (l0, l1, w.body.blood, b_leave))

print("== T2 a short absence (<= 25 clock s) from a v1 kind whose tick does not look at the mirror")
H = HS.stand_h(); hive = HS.v2_hive(H, kinds=("loom",)); dev = next(iter(hive["devices"].values()))
hive["eco"]["power"]["bank"] = [1.0] * 3; hive["eco"]["power"]["band"] = ["full"] * 3
n = M.person(H, "w", seed=3); print("  put:", H.devices.put(n, dev["id"])); M.ticks(H, 3.0, 1.0); s0 = n.d["med"]["strain"]
M.leave(H, n); 
for _ in range(2): H.s.clock.t += 12.0; H.devices.work(hive, 12.0, H.now())
s1 = H.s.npcs.index["w"]["med"]["strain"]; w = M.come(H, "w"); M.ticks(H, 1.3, 1.0, work=False)
print("  loom: strain %.4f on leaving, %.4f after 24 s in the background, %.4f a second after her return" % (s0, s1, w.d["med"]["strain"]))

print("== T3 on_free that hurts, tick that wounds: put back and counted")
def bad_free(self, H, hive, dev, slot, nid, n, by, how):
    if n is not None: D.ache(n.body, "back", 0.6, add=True)
swap(on_free=bad_free); H, hive, dev, n = putin(); M.ticks(H, 1.4, 1.0); p0 = n.body.parts["back"]["pain"]
_, said = quiet(lambda: H.devices.release(n, "freed")); print("  back pain %.2f -> %.2f; GUARDED %s" % (p0, n.body.parts["back"]["pain"], dict(D.GUARDED))); print("  said:", said.strip()[:240]); D.GUARDED.clear()
def bad_tick(self, H, hive, dev, slot, n, ah, dtc, now):
    n.body.parts["l_hand"]["hp"] -= 5; n.body.blood *= .5; return []
swap(tick=bad_tick); H, hive, dev, n = putin(); hp = n.body.parts["l_hand"]["hp"]; b = n.body.blood
_, said = quiet(lambda: M.ticks(H, 1.4, 1.0)); print("  hand hp %s -> %s, blood %.0f -> %.0f; GUARDED %s" % (hp, n.body.parts["l_hand"]["hp"], b, n.body.blood, dict(D.GUARDED))); D.GUARDED.clear()

print("== T4 an exception in a hook")
def boom(self, *a, **k): raise ValueError("x")
swap(tick=boom); H, hive, dev, n = putin(); _, said = quiet(lambda: M.ticks(H, 3.4, 1.0)); print("  held still:", bool(n.d.get("ahold")), "errors.counts():", errors.counts()); errors.reset()
swap(bg=D._session_bg(boom)); H, hive, dev = M.stand(); o = M.person(H, "o", world=False); HS.hold_out(H, hive, dev, o); H.s.clock.t += 50
_, said = quiet(lambda: H.devices.work(hive, 50.0, H.now())); print("  bg:", errors.counts()); errors.reset()
swap(work=boom); H, hive, dev, n = putin(); _, said = quiet(lambda: H.devices.work(hive, 1.0, H.now())); print("  work:", errors.counts()); errors.reset()
swap(st0=lambda self, dev: {"on": True, "beat": 0.0, "loop": 0.0, "secret": [1, 2]}); H, hive, dev = M.stand(); print("== T5 a private key in st: record", dev["st"], "tile", H.devices.tile(hive, dev)["st"])

print("== T6 rounding a sum")
class R4(type(base)):
    def strain(self, med, h):
        super().strain(med, h); med["strain"] = round(med["strain"], 4)
for K_ in (type(base), R4):
    D.KINDS[KEY] = K_(); out = []
    for step in (150.0, 1.0):
        H, hive, dev = M.stand(near=False, power=0.42); o = M.person(H, "o", world=False); HS.hold_out(H, hive, dev, o); t = 0
        while t < 150: H.s.clock.t += step; H.devices.work(hive, step, H.now()); t += step
        out.append(H.s.npcs.index["o"]["med"]["strain"])
    print("  %s: one step %.4f, 150 steps %.4f" % (K_.__name__, *out))
D.KINDS[KEY] = base

print("== T7 the registry's substring scan of row words")
import test_hollow_registry as REG
for word in ("a cluster of warm loops", "the carousel", "a bone scraper", "drapes over her", "a trapeze bar", "no begging helps", "a lustrous bar", "caulked joints"):
    row = KS.SPECS[KEY]; keep = row["describe"]; row["describe"] = word
    b = io.StringIO()
    with contextlib.redirect_stdout(b): REG.strings()
    row["describe"] = keep; print("  %-28s %s" % (word, b.getvalue().split()[0]))

print("== T8 an intimate or unknown touch in a row")
import copy, kspec_demo
from sentient.life import body as BODY
print("  touchable:", [p for p in BODY.PARTS if D.touchable(p)], "never:", [p for p in BODY.PARTS if not D.touchable(p)])
for part in ("chest", "no_such_part"):
    r = copy.deepcopy(kspec_demo.ROW); r["body"]["touches"] = ((part, "pressure", .2),)
    try: KS._K(**r); print("  %s: the strict row check lets it pass; felt: %s" % (part, D.sense(HS.woman(HS.stand_h(), "z").body, part, "pressure", .2)))
    except Exception as e: print("  %s refused: %s" % (part, e))
print("== T9 junk in a saved hive")
for what, junk in (("consoles", 5), ("consoles", True), ("body", [["x", 0, 0, 0]]), ("body", 7), ("occ", None), ("proc", []), ("st", None)):
    H, hive, dev = M.stand()
    if what == "consoles": hive["consoles"] = junk
    else: dev[what] = junk
    dev.pop("g", None)
    try:
        _, said = quiet(lambda: (H.devices.index_hive(hive), H.devices.tile(hive, dev))); print("  %s = %r: loads%s" % (what, junk, "; said " + said.strip().splitlines()[-1][:120] if said.strip() else ""))
    except Exception as e: print("  %s = %r: %s %s" % (what, junk, type(e).__name__, e))
errors.reset()
print("== T10 the decorators the wrong way round (@from_spec outside @register)")
import importlib.util, re
src = open(M.HERE + "/dev_demo.py").read()
bad = re.sub(r"@register[^\n]*\n@from_spec", "@from_spec\n@register", src)
assert bad != src
for name, text in (("right", src), ("wrong", bad)):
    KS.SPECS[KEY] = KS._K(**kspec_demo.ROW)
    ns = {"__name__": "sentient.hollow.dev_demo_x", "__package__": "sentient.hollow"}
    try:
        _, said = quiet(lambda: exec(compile(text, "dev_demo_%s.py" % name, "exec"), ns)); k = D.KINDS[KEY]
        C = P.compiled(KEY); print("  %s: free label %r, class verbs %s, compiled verbs %s, said %r" % (name, C.verbs["free"].label if "free" in C.verbs else None, k.verbs, sorted(C.verbs), said.strip()[:200]))
    except Exception as e: print("  %s: %s: %s" % (name, type(e).__name__, str(e)[:300]))
print("== T11 what the ledger is told by eco_units of a stopped bench without the running() test")
D.KINDS[KEY] = base; KS.SPECS[KEY] = KS._K(**kspec_demo.ROW)
swap(eco_units=lambda self, hive, dev, res, occ: float(len(occ))); H, hive, dev, n = putin(); ECO.sabotage(H, hive, dev, "stop", "p")
print("  made of salt in an hour while stopped: %.2f (with the test: %.2f)" % (ECO.made(H, hive, dev, "salt", 1.0), (D.KINDS.__setitem__(KEY, base), ECO.made(H, hive, dev, "salt", 1.0))[1]))
print("== T12 who counts as working past her session's end out of the world")
H, hive, dev = M.stand(near=False); o = M.person(H, "o", world=False); HS.hold_out(H, hive, dev, o); sm = H.s.npcs.index["o"]; end = sm["taken"]["end_t"]; H.s.clock.t = end + 10; H.devices.work(hive, 10.0, H.now())
print("  10 s past her end: sdone %s, ECO.made for an hour %.2f, the demo's own hours %.2f" % (sm["taken"].get("sdone"), ECO.made(H, hive, dev, "salt", 1.0), base.hours(H, dev, ECO.occ_of(H, dev)[dev["id"]][0], 10.0, H.now())))
print("== T13 the mind: a flag while she is out cold")
H, hive, dev, n = putin(); M.ticks(H, 1.4, 1.0); n.d["ahold"]["fidget"] = 0.8
n.body.effects.append(["sedation", 0.97, 25.0]); M.ticks(H, 6.0, 1.0); print("  unconscious", n.body.unconscious, "fidget", round(n.d["ahold"].get("fidget", 0), 2), "mode", n.ahold_rt["mode"])
