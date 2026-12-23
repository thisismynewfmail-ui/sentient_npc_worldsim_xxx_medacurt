"""Small reproductions of the traps, on the real modules with the demo mounted and changed in memory."""
import sys, os, random, collections
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind"
sys.path.insert(0, D)
from mount import mount, PREVIEW
M = mount("demo", os.environ.get("TREE", PREVIEW), D + "/tree")
KS, CL, CM, DV, PT, SOC, AMB = (M[k] for k in ("kindspec", "captive_lines", "captive_mind", "devices", "panel_text", "social", "ambient"))
import hollowstand as HS
random.seed(3)
def stall(women=1, seed=3):
    H = HS.stand_h(); hive = HS.v2_hive(H, kinds=("demo",)); dev = HS.device(H, hive, "demo")
    H.s.player.pos = [dev["a"][0] + 4.5, dev["a"][1], dev["a"][2] - 3.5]
    w = []
    for i in range(women):
        n = HS.woman(H, "w%d" % i, seed=seed * 10 + i, age=30.0 + i); n.d["town"] = "t1"
        H.s.npcs.active[n.id] = n; assert H.devices.put(n, dev["id"], i, by="a1") is None; w.append(n)
    return H, hive, dev, w
def sec(H, w, k=1, before=None):
    for i in range(k):
        for n in w:
            if before: before(n)
        for _ in range(20):
            H.s.clock.t += 0.05; H.s.tick_n += 1
            for n in w:
                if n.d.get("ahold"): H.devices.update_held(n, 0.05, 0.001, H.now())
def head(x): print("\n== " + x)

head("1. an own mode called 'talk' against 'whisper', the same scores: how long each lasts at a stretch")
def runs(name):
    row = {k: (dict(v) if isinstance(v, dict) else v) for k, v in KS.SPECS["demo"]["mind"].items()}
    old = KS.SPECS["demo"]["mind"]
    row["modes"] = tuple(name if m == "whisper" else m for m in row["modes"])
    KS.SPECS["demo"]["mind"] = row; CM.load_minds(("demo",))
    k = DV.KINDS["demo"]; f0 = type(k).scores
    type(k).scores = lambda self, c, d, cm, now: {m: (1.0 if m == name else 0.45) for m in row["modes"]}
    try:
        H, hive, dev, w = stall(2); out = []; cur = None
        for _ in range(240):
            sec(H, w); m = w[0].ahold_rt.get("cm")
            if m == name: out.append(1) if cur != name else out.__setitem__(-1, out[-1] + 1)
            cur = m
    finally:
        type(k).scores = f0; KS.SPECS["demo"]["mind"] = old; CM.load_minds(("demo",))
    return out
for nm in ("whisper", "talk", "answer"):
    r = runs(nm); print("   %-8s %d stretches, seconds each: %s" % (nm, len(r), r[:14]))

head("2. she faints while faltering: what the device reads, and what becomes of the events and the player's words meanwhile")
H, hive, dev, (n,) = stall()
CM._force(CM._rt(H, n, H.now()), "demo", "falter", 60.0, H.now()); sec(H, [n], 4)
ah = n.d["ahold"]; print("   awake: mode %s, flag falter %.2f" % (n.ahold_rt["cm"], ah["falter"]))
import types
n.body.unconscious = True
n.body.consciousness = 0.1
upd = getattr(n.body, "update", None)
def cold(x): x.body.unconscious = True; x.body.consciousness = 0.1
beats = ah["beats"]; mem = len(n.mind.memories)
for i in range(10):
    cold(n)
    if i == 3: n.ahold_rt.setdefault("ev", []).append("catch"); ah["phrase_ev"] = "help"
    CM.tick(H, n, hive, dev, DV.KINDS["demo"], ah, n.ahold_rt, 1.0, H.now() + i, [])
print("   10 s unconscious: mode %s, flag falter still %.2f; the catch's memory: %s; the player's words: %s" % (n.ahold_rt["cm"], ah["falter"], len(n.mind.memories) > mem, "gone unheard" if "phrase_ev" not in ah and "heard" not in CM._cm(n) else "heard"))

head("3. a bare % in an event's memory")
from sentient.core import errors
import io, contextlib
for text in ("The beat fell by 5 % of itself", "The beat fell to 5 % and it listened"):
    H, hive, dev, (n,) = stall(); sec(H, [n], 2)
    old = CM.KEVENTS[("demo", "catch")]
    CM.KEVENTS[("demo", "catch")] = old[:4] + ((text, -.5, .6),)
    e = io.StringIO()
    with contextlib.redirect_stderr(e):
        n.ahold_rt.setdefault("ev", []).append("catch"); sec(H, [n], 1)
    CM.KEVENTS[("demo", "catch")] = old
    err = [x for x in e.getvalue().split("\n") if "Error" in x]
    print("   %r -> error: %s; mode after: %s (the row says panic); memory: %r" % (text, err[-1][:90] if err else "none", n.ahold_rt.get("cm"), [m["text"][:70] for m in n.mind.memories if "beat fell" in m["text"]]))

head("4. social.range without adjacent / 'row' within one device")
for adj, rng in (("string", 1.6), (None, 1.6), ("row", 1.6), ("ring", 1.6), ("tier", 1.6)):
    KS.SPECS["demo"]["social"] = {"adjacent": adj, "range": rng, "channel": None}
    H, hive, dev, w = stall(4); SOC._GROUPS.clear()
    g = sorted((a[1], b[1]) for a, b, _ in SOC._groups(hive) if a[0] == dev["id"] == b[0])
    print("   adjacent %-8s in the world her neighbours within %.1f m; out of the world pairs of this device: %s" % (adj, SOC.range_of("demo"), g))
KS.SPECS["demo"]["social"] = {"adjacent": "string", "range": 1.6, "channel": None}

head("5. her hope: an event's ('hope', x) against cm['hope']")
H, hive, dev, (n,) = stall(); sec(H, [n], 2)
CM.KEVENTS[("demo", "lull")] = (None, 0.0, None, (("hope", 0.4, "a door stood open"),), None)
h0, e0 = CM._cm(n)["hope"], n.mind.emotions.get("hope", 0.0)
n.ahold_rt.setdefault("ev", []).append("lull"); sec(H, [n], 1)
print("   the feeling: %.2f -> %.2f; the hope that drives despair, call and plead: %.3f -> %.3f" % (e0, n.mind.emotions.get("hope", 0.0), h0, CM._cm(n)["hope"]))

head("6. the once-a-hold flags: 24 are kept")
ah = {"fl": []}; CM._flag(ah, "ev:catch")
for i in range(24): CM._flag(ah, "sight:%d" % i)
print("   after 24 other flags the first is new again: %s" % CM._flag(ah, "ev:catch"))

head("7. a touch by one of them: the flinch")
for modes in (("endure", "press", "falter", "skew", "despair"), ("endure", "press", "resist", "despair")):
    row = dict(KS.SPECS["demo"]["mind"]); old = KS.SPECS["demo"]["mind"]; row["modes"] = modes
    row["hm"] = {k: v for k, v in row["hm"].items() if k in modes}; row["will"] = {k: v for k, v in row["will"].items() if k in modes}
    KS.SPECS["demo"]["mind"] = row; CM.load_minds(("demo",))
    H, hive, dev, (n,) = stall(); sec(H, [n], 2); H.s.npcs.index["a1"] = {"hcaste": "keeper"}
    n.mind.emotions["fear"] = 1.0; CM.on_touch(H, n, {"source": "a1", "kind": "grab"}, n.d["ahold"], n.ahold_rt)
    print("   modes %s -> forced: %s" % (modes, n.ahold_rt.get("force") and n.ahold_rt["force"][0]))
    KS.SPECS["demo"]["mind"] = old; CM.load_minds(("demo",))
