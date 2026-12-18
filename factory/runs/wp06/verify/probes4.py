"""WP-06 verifier probes, part 4: a finished session whose kind's exits lead only to working kinds."""
import importlib.util, os, random, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location("t2", os.path.join(ROOT, "tests", "test_hollow_cantor2.py"))
T = importlib.util.module_from_spec(spec)
spec.loader.exec_module(T)
A = T.A
woman, dev, snap, run, NOW, GH = T.woman, T.dev, T.snap, T.run, T.NOW, T.GH
tag = {"line:torque": {"until": NOW + 6 * GH, "by": "player"}}
w = woman("m", st="done", kind="memory", dev="mem1", end_t=NOW - 1.0, moved_t=NOW - 9 * GH)
devs = [dev("mem1", "memory", free=0), dev("shelf1", "shelfward", free=5), dev("ory1", "orrery", free=1)]
for label, s in (("tagged", snap([w], devs, tags=tag, wants={})), ("untagged, no want", snap([w], devs, wants={}))):
    mv = run(s)
    print("PROBE R1 finished Memory Loom reading (%s): moves %r" % (label, [(m.nid, m.kind, m.why) for m in mv]))
    if not mv:
        print("CONFIRMED R1 %s: she stays held past end_t with a free niche" % label)

# R2 a Hush Cradle stay ended by end_t, the cradle's own 'rested' exit NOT met (strain 0.3, hush 0.1): routed by
#    _done_to through that exit's destinations (@wants -> the doctrine's draws) with no want and no recovery reserve
c = woman("c", st="done", kind="cradle", dev="crd1", end_t=NOW - 1.0, moved_t=NOW - 9 * GH,
          med={"strain": 0.3, "hush": 0.1})
devs = [dev("crd1", "cradle", free=0), dev("shelf1", "shelfward", free=5), dev("ory1", "orrery", free=1)]
mv = run(snap([c], devs, wants={}))
print("PROBE R2 cradle stay ended, not rested, wants {}: moves %r" % ([(m.nid, m.kind, m.why, m.prio) for m in mv],))
if any(m.kind == "orrery" for m in mv):
    print("CONFIRMED R2 a not-rested woman leaves the Hush Cradle straight for a blood draw with no want")
ex = A.exits(snap([c], devs))
print("PROBE R2 exits(): %r" % (ex,))
lab = [dev("crd1", "cradle", free=0), dev("shelf1", "shelfward", free=5), dev("st1", "stepmill", free=4)]
mv = run(snap([c], lab, wants={}, doctrine="labor"))
print("PROBE R2b labor hive: moves %r" % ([(m.nid, m.kind, m.why, m.prio) for m in mv],))
if any(m.kind == "stepmill" for m in mv):
    print("CONFIRMED R2b ... and in a labor hive straight onto the crowned Endless Stair")

# R3 a finished Echo session in a labor hive whose rosters run (a Somnarium built): routed by _done_to to the
#    doctrine's labour (shift kinds, crowned) outside the rosters, with no want
e = woman("e", st="done", kind="echo", dev="ec1", end_t=NOW - 1.0, moved_t=NOW - 9 * GH)
devs = [dev("ec1", "echo", free=0), dev("som1", "somnarium"), dev("shelf1", "shelfward", free=5),
        dev("st1", "stepmill", free=4), dev("gv1", "galvanic", free=8)]
s = snap([e], devs, wants={}, doctrine="labor")
print("PROBE R3 rosters_run=%s" % A.rosters_run(s))
mv = run(s)
print("PROBE R3 finished Echo session, labor hive, rosters running, wants {}: moves %r"
      % ([(m.nid, m.kind, m.why, m.prio, T.MODEL[m.kind]["crowned"] if m.kind else None) for m in mv],))
if any(m.kind in ("stepmill", "galvanic", "galley", "loom", "dynamo", "yoke") for m in mv):
    print("CONFIRMED R3 a shift kind staffed by allocate (outside the rosters), no want")
devs2 = [dev("ec1", "echo", free=0), dev("som1", "somnarium"), dev("shelf1", "shelfward", free=5),
         dev("st1", "stepmill", free=4)]
mv = run(snap([e], devs2, wants={}, doctrine="labor"))
print("PROBE R3b no String built: moves %r" % ([(m.nid, m.kind, m.why, m.prio, T.MODEL[m.kind]["crowned"]) for m in mv],))
if any(T.MODEL[m.kind]["crowned"] for m in mv if m.kind):
    print("CONFIRMED R3b ... onto crowned labour (the Endless Stair)")
