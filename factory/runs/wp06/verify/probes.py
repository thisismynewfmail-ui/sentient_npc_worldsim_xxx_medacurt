"""WP-06 verifier probes (run from a worktree root through hrun light):
    hrun wp06-v light 120 /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp06/verify/probes.py
Each probe prints PROBE <name>: <result> and, when the suspicion is confirmed, a line starting CONFIRMED."""
import importlib.util
import os
import random
import sys

ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t2", os.path.join(ROOT, "tests", "test_hollow_cantor2.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
A, K = T.A, T.K
woman, dev, snap, run, NOW, GH, GD, MODEL = T.woman, T.dev, T.snap, T.run, T.NOW, T.GH, T.GD, T.MODEL


def say(name, ok_bug, msg):
    print("PROBE %s: %s" % (name, msg))
    if ok_bug:
        print("CONFIRMED %s" % name)


# ---------------------------------------------------------------- P1 (F2) place_one "returned" -> doctrine's own kinds
def p1():
    w = woman("e", st="new", kind=None, dev=None, notes={"escape": 1}, deck=3, hall="works")
    lab = [dev("st1", "stepmill", free=4), dev("shelf1", "shelfward", free=5)]
    p = A.place_one(snap([w], lab, doctrine="labor"), w, "returned")
    crowned = p is not None and MODEL[p.kind]["crowned"]
    say("P1a returned escapee, labor hive", crowned,
        "place_one(.., 'returned') -> %s (crowned=%s); intake -> %s" % (
            p and (p.kind, p.prio, p.why), crowned,
            (lambda q: q and q.kind)(A.place_one(snap([w], lab, doctrine="labor"), w, "intake"))))
    hv = [dev("ory1", "orrery", free=1), dev("shelf1", "shelfward", free=5)]
    p = A.place_one(snap([w], hv, doctrine="harvest"), w, "returned")
    say("P1b returned escapee, harvest hive", p is not None and p.kind == "orrery",
        "place_one(.., 'returned') -> %s" % (p and (p.kind, p.prio, p.why),))
    w2 = woman("e2", st="hold", kind="shelfward", dev="shelf1", notes={"escape": 1}, deck=3, hall="works")
    p = A.place_one(snap([w2], lab, doctrine="labor"), w2, "freed")
    say("P1c any other why ('freed'), labor hive", p is not None and MODEL[p.kind]["crowned"],
        "place_one(.., 'freed') -> %s" % (p and (p.kind, p.prio),))


# ---------------------------------------------------------------- P2 (F1(2)) a tagged swap appointment by kind
def p2():
    tag = {"line:torque": {"until": NOW + 6 * GH, "by": "player"}}
    old = woman("old", st="sess", kind="inmost", dev="inm1", end_t=NOW + 0.5 * GH)
    new = woman("new", held_h=100.0)
    devs = [dev("inm1", "inmost", free=0), dev("inm2", "inmost", free=1)]
    ap = [{"nid": "new", "kind": "inmost", "why": "handover", "swap": "old"}]
    mv = run(snap([old, new], devs, appointments=ap, tags=tag))
    to_free = [m for m in mv if m.nid == "new" and m.dest == "inm2"]
    old_moved = [m for m in mv if m.nid == "old"]
    say("P2a tagged swap named by kind", bool(to_free) and not old_moved,
        "moves %r - the incoming woman put at a FREE place while the outgoing stays in session" % (mv,))
    out = woman("out", st="sess", kind="orrery", dev="ory1", end_t=NOW + 3 * GH, med={"hb": 0.1})
    inc = woman("inc")
    devs = [dev("ory1", "orrery", free=0), dev("ory2", "orrery", free=1), dev("shelf1", "shelfward")]
    ap = [{"nid": "inc", "kind": "orrery", "why": "press", "swap": "out"}]
    mv = run(snap([out, inc], devs, appointments=ap, tags=tag))
    say("P2b tagged swap by kind (orrery)", any(m.nid == "inc" and m.dest == "ory2" for m in mv)
        and not any(m.nid == "out" for m in mv),
        "moves %r" % (mv,))
    # held women before/after (sessions at working kinds): the tagged hive adds one
    ap = [{"nid": "old", "kind": "inmost", "why": "handover", "swap": "old"}]
    old2 = dict(old, end_t=NOW + 0.5 * GH)
    devs = [dev("inm1", "inmost", free=0), dev("inm2", "inmost", free=1)]
    mv = run(snap([old2], devs, appointments=ap, tags=tag))
    say("P2c tagged appointment whose swap is herself", any(m.nid == "old" and m.dest == "inm2" for m in mv),
        "moves %r" % (mv,))


# ---------------------------------------------------------------- P3 rosters: the now argument vs the snapshot's now
def p3():
    T_ = NOW + 3 * 8 * GH + 8 * GH            # a shift with n % 3 == ? computed below
    n = A.shift_n(T_)
    if n % 3 == 0:
        T_ += 8 * GH
        n = A.shift_n(T_)
    groups = [[], [], []]
    groups[n % 3] = ["a1", "a2", "a3"]           # this shift's group: three ready
    groups[(n - 1) % 3] = ["b1"]                 # last shift: one worker
    rest = [i for i in range(3) if i not in (n % 3, (n - 1) % 3)][0]
    groups[rest] = ["c1", "c2", "c3", "c4"]
    ws = [woman(x, roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1") for x in groups[n % 3]]
    ws += [woman("b1", roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", med={"strain": 0.5})]
    ws += [woman(x, roster="galley", group="off", st="hold", kind="shelfward", dev="shelf1") for x in groups[rest]]
    devs = [dev("gal1", "galley", free=7), dev("som1", "somnarium", free=4), dev("shelf1", "shelfward", free=9)]
    tag = {"line:sap": {"until": T_ + 4 * GH, "by": "player"}}
    s = snap(ws, devs, levels={"line": {"sap": 0.2}}, shift={"n": n, "roster": {"galley": groups}},
             doctrine="labor", tags=tag)
    s_now = dict(s, now=T_)
    s_nonow = {k: v for k, v in s.items() if k != "now"}
    a = A.rosters(s_now, random.Random(1))
    b = A.rosters(s_nonow, random.Random(1), now=T_)
    wa = [m.nid for m in a["moves"] if m.why == "to work"]
    wb = [m.nid for m in b["moves"] if m.why == "to work"]
    say("P3 rosters(now=T) with a snapshot lacking 'now' while tagged", len(wb) > len(groups[(n - 1) % 3]),
        "with snap now: to work %r (targets %r); with now= only: to work %r (targets %r); last shift worked %d"
        % (wa, a["targets"], wb, b["targets"], len(groups[(n - 1) % 3])))
    s_other = dict(s, now=T_ - 8 * GH)        # the snapshot one shift behind the now argument
    c = A.rosters(s_other, random.Random(1), now=T_)
    wc = [m.nid for m in c["moves"] if m.why == "to work"]
    say("P3b rosters(now=T) with the snapshot's now one shift earlier", len(wc) > len(groups[(n - 1) % 3]),
        "to work %r (targets %r)" % (wc, c["targets"]))


# ---------------------------------------------------------------- P4 rosters: budget spent -> via None
def p4():
    n = A.shift_n(NOW)
    groups = [[], [], []]
    groups[n % 3] = ["a1"]
    groups[(n - 1) % 3] = ["b1"]
    ws = [woman("a1", roster="galley", group="work", st="hold", kind="shelfward", dev="shelf1"),
          woman("b1", roster="galley", group="sleep", st="sess", kind="galley", dev="gal1", med={"strain": 0.5})]
    devs = [dev("gal1", "galley", free=7), dev("som1", "somnarium"), dev("shelf1", "shelfward")]
    s = snap(ws, devs, levels={"line": {"sap": 0.2}}, shift={"n": n, "roster": {"galley": groups}},
             doctrine="labor", movers={"world": 0, "calls": 0, "bg": 0})
    ro = A.rosters(s, random.Random(1))
    nonevia = [(m.nid, m.kind, m.why, m.via) for m in ro["moves"] if m.via is None]
    say("P4 rosters with the movers' budget spent", bool(nonevia),
        "moves with via None (the Move contract: None = no mover, she stays where she is): %r" % nonevia)


# ---------------------------------------------------------------- P5 (F-10) ledger readings ignore the confidence
def p5():
    devs = [dev("ory1", "orrery", free=1)]
    s = snap([], devs, ledger_mean={"ledger.hb": 0.5})
    sure = woman("sure", ledger={"hb": 0.0, "g": {"c": 1.0}})
    unsure = woman("unsure", ledger={"hb": 0.0, "g": {"c": 0.2}})
    unknown = woman("unknown", ledger=None)
    fs, fu, fk = (A.fit(x, "orrery", s) for x in (sure, unsure, unknown))
    say("P5a an uncertain blood reading (c 0.2) is read as exact", abs(fu - fs) < 1e-9 and abs(fu - fk) > 1e-6,
        "fit orrery: confident %.4f, confidence 0.2 %.4f, unknown (mean) %.4f" % (fs, fu, fk))
    devs = [dev("th1", "thorn", free=1)]
    s = snap([], devs, ledger_mean={"ledger.titre": 0.5})
    a = A.fit(woman("t1", ledger={"titre": 1.0, "g": {"c": 0.1}}), "thorn", s)
    b = A.fit(woman("t2", ledger=None), "thorn", s)
    say("P5b thorn titre with confidence 0.1", abs(a - b) > 1e-6, "fit thorn: c 0.1 %.4f vs mean %.4f" % (a, b))
    # does it change who is picked?  two women: the uncertain 'best donor' vs a confident average one
    ws = [woman("u", ledger={"hb": 0.0, "g": {"c": 0.2}}, hall="sanguine"),
          woman("v", ledger={"hb": 0.03, "g": {"c": 1.0}}, hall="sanguine")]
    mv = run(snap(ws, [dev("ory1", "orrery", free=1)], wants={"orrery": 1.0}, ledger_mean={"ledger.hb": 0.5}))
    say("P5c the uncertain reading wins the draw", [m.nid for m in mv] == ["u"], "moves %r" % [(m.nid, m.kind) for m in mv])


# ---------------------------------------------------------------- P6 re-assignment past a stop
def p6():
    w = woman("lu", st="sess", kind="lung", dev="lu1", end_t=NOW + 4 * GH, since=NOW - 3 * GH,
              body={"nausea": 0.5})
    devs = [dev("lu1", "lung", free=5, jam=True), dev("lu2", "lung", free=6)]
    mv = run(snap([w], devs))
    say("P6 a woman past one of the kind's own stops re-assigned to continue", any(m.why.startswith("reassign") for m in mv),
        "moves %r" % (mv,))


# ---------------------------------------------------------------- P7 a minor/man held with no dev recorded
def p7():
    m1 = woman("m1", age=17.0, st="hold", kind="shelfward", dev=None)
    mv = run(snap([m1], [dev("shelf1", "shelfward")]))
    say("P7 a minor holding in a niche with no dev id is not let go", not any(m.nid == "m1" for m in mv),
        "moves %r" % (mv,))


# ---------------------------------------------------------------- P8 fit() ignores the passed record when the snapshot lists her
def p8():
    w = woman("x", med={"plasma": 0.05})
    s = snap([w], [dev("fr1", "frame")])
    w2 = dict(w, med=dict(w["med"], plasma=0.3))     # the caller's newer record: fails the frame's entry
    say("P8 fit(c) reads the snapshot's record of the same nid, not c", A.fit(w2, "frame", s) > 0,
        "fit(frame) with plasma 0.3 passed: %.4f (snapshot has plasma 0.05)" % A.fit(w2, "frame", s))


# ---------------------------------------------------------------- P9 the tags' own now vs the decision's now in shift_targets
def p9():
    built = [dev("gal1", "galley"), dev("som1", "somnarium")]
    s = snap([], built, levels={"line": {"sap": 0.2}}, doctrine="labor",
             tags={"line:sap": {"until": NOW + 4 * GH}}, shift={"n": A.shift_n(NOW), "roster": {}})
    s2 = {k: v for k, v in s.items() if k != "now"}
    say("P9 shift_targets: tagged with now in snap vs absent", A.shift_targets(s) != A.shift_targets(s2),
        "targets with now %r ; without now %r" % (A.shift_targets(s), A.shift_targets(s2)))


for f in (p1, p2, p3, p4, p5, p6, p7, p8, p9):
    try:
        f()
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("PROBE %s: ERROR %s: %s" % (f.__name__, type(e).__name__, e))
