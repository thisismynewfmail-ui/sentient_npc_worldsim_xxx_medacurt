"""WP-06 verifier probes, part 2 (appointments vs min_h / rosters / active sessions; renewal chains; F2 live test)."""
import importlib.util, os, random, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t2", os.path.join(ROOT, "tests", "test_hollow_cantor2.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
A, K = T.A, T.K
woman, dev, snap, run, NOW, GH, GD, MODEL = T.woman, T.dev, T.snap, T.run, T.NOW, T.GH, T.GD, T.MODEL


def say(name, bug, msg):
    print("PROBE %s: %s" % (name, msg))
    if bug:
        print("CONFIRMED %s" % name)


# Q1 an appointment pulls a woman out of an active session before its min_h
w = woman("a", st="sess", kind="lattice", dev="lat1", since=NOW - 0.2 * GH, end_t=NOW + 3.8 * GH)
devs = [dev("lat1", "lattice", free=5), dev("th1", "thorn", free=1)]
mv = run(snap([w], devs, appointments=[{"nid": "a", "kind": "thorn", "why": "press"}]))
say("Q1 appointment out of an active session (0.2 gh into a 4 gh Lattice session, min_h %r)"
    % MODEL["lattice"]["session"].get("min_h"), any(m.nid == "a" and m.kind == "thorn" for m in mv), "moves %r" % (mv,))

# Q2 an appointment pulls a roster's working woman off her shift
w = woman("b", st="sess", kind="galley", dev="gal1", roster="galley", group="work", end_t=NOW + 6 * GH,
          since=NOW - 2 * GH)
devs = [dev("gal1", "galley", free=7), dev("th1", "thorn", free=1), dev("som1", "somnarium")]
mv = run(snap([w], devs, appointments=[{"nid": "b", "kind": "thorn", "why": "press"}]))
say("Q2 appointment for a roster's working woman mid-shift", any(m.nid == "b" and m.kind == "thorn" for m in mv),
    "moves %r" % (mv,))

# Q3 renewal chain: a finished Lung session renewed in place, decision after decision (moved_t untouched by alloc)
w = woman("c", st="done", kind="lung", dev="lu1", end_t=NOW - 1.0, moved_t=NOW - 9 * GH, since=NOW - 8 * GH)
devs = [dev("lu1", "lung", free=5), dev("shelf1", "shelfward")]
mv = run(snap([w], devs, wants={"lung": 0.5}))
say("Q3 a finished 8-gh Lung session renewed in place (R3: '8 gh -> niche')",
    any(m.nid == "c" and m.dest == "lu1" and m.via is None for m in mv), "moves %r" % (mv,))

# Q4 F2's registry test on the live registry: how many answer kinds exist there (vacuous?)
plan = A.plan_of(None)
present = sorted({k for a in A.ANSWERS.values() for k in a.get("kinds", ()) if k in plan.kinds})
say("Q4 check_answers(None) covers answer kinds on the live registry", not present,
    "answer source kinds present live: %r of %r; live kinds %r" % (present, sorted({k for a in A.ANSWERS.values() for k in a["kinds"]}), plan.order))

# Q5 a done woman whose kind's first exit leads to a working kind: chained into a new working session at prio 2
#    without a want (the needs phase's threshold/wants bypassed) - consoler from a calm-but-? Lung
w = woman("d", st="done", kind="lung", dev="lu1", end_t=NOW - 1.0, mind={"fear": 0.65}, moved_t=NOW - 9 * GH)
devs = [dev("lu1", "lung", free=5), dev("con1", "consoler"), dev("shelf1", "shelfward")]
mv = run(snap([w], devs, wants={}))
say("Q5 done -> first exit's destinations (Lung -> Consoler) with no want", any(m.kind == "consoler" for m in mv),
    "moves %r" % (mv,))

# Q6 the view's 'short' (docstring: kinds wanted with no place filled)
devs = [dev("ory1", "orrery", free=0), dev("ory2", "orrery", free=1)]
v = A.view(snap([], devs, needs={"haem": 0.6}))
say("Q6 view short lists a kind that has places filled", "orrery" in v["decks"][2]["short"],
    "deck 2 %r" % v["decks"][2])

# Q7 junk snapshots: allocate/rosters/place_one/view never raise
bad = []
for s in (None, {}, {"cands": "x"}, {"cands": [None, 3, {"nid": None}], "devices": [None, {"id": None}]},
          {"kinds": {}, "cands": [woman("z")], "devices": [dev("lat1", "lattice")], "now": float("nan")},
          {"cands": [woman("y", st="sess", end_t=float("nan"), ask=3)], "movers": {"world": "x"}},
          {"tags": {"a": None, "b": {"until": "soon"}}, "care_critical": {"deck:x": True, "debt:": True}},
          {"shift": {"roster": {"galley": [["a"], None]}}, "devices": [dev("som1", "somnarium"), dev("gal1", "galley")]}):
    for fn in (lambda s: A.allocate(s, NOW, random.Random(1)), lambda s: A.rosters(s, random.Random(1)),
               lambda s: A.place_one(s, woman("p"), "intake"), lambda s: A.view(s), lambda s: A.exits(s)):
        try:
            fn(s)
        except Exception as e:
            bad.append((repr(s)[:60], type(e).__name__, str(e)[:80]))
say("Q7 junk snapshots raise", bool(bad), "errors %r" % bad[:6])
