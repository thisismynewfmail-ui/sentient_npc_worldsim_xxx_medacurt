"""P2: the registry-driven sites against wave 0's literal v1 rules, by hand (not through the fixture):
flags (sitting/working/faint-rest), recovery kinds for every vital, temp bands, session caps (end_t), stores, menders,
staff sources, the feeders, CROWNED, the staff and show gates at and around their marks (and junk)."""
import math, os, sys, json
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
from sentient.hollow import kindspec as K
from sentient.hollow import devices as D
from sentient.hollow import cantor as C
V1 = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat", "rest", "nexus")
bad = []
def chk(ok, what):
    print(("ok   " if ok else "BAD  ") + what)
    if not ok: bad.append(what)
# flags: old rules by pose
for k in V1:
    pose = D.KINDS[k].pose
    old = {"sitting": pose in ("loom", "memory"), "working": pose in ("loom", "wheel"), "lies": pose in ("berth", "cradle", "beam")}
    for g in (1, 2):
        new = D.held_flags(k, g)
        if new != old:
            print("   flags differ %s gen%d: old %s new %s" % (k, g, old, new))
    chk(D.held_flags(k, 1) == old or k == "echo", "flags gen1 %s == v1 (echo excepted: seated)" % k)
print("   echo flags gen1:", D.held_flags("echo", 1))
for v in list(K.VITALS) + [None, "junk"]:
    chk(D.recovery_kinds(v, 1) == ("cradle", "berth"), "recovery_kinds(%r, 1) == (cradle, berth): %s" % (v, D.recovery_kinds(v, 1)))
for v in list(K.VITALS) + [None]:
    print("   recovery_kinds(%r, 2) = %s" % (v, D.recovery_kinds(v, 2)))
for k in V1:
    for g in (1, 2):
        chk(D.temp_band(k, g) == (35.9, 37.7), "temp_band(%s, %d) == hall band: %s" % (k, g, D.temp_band(k, g)))
hive1, hive2 = {"id": "h1"}, {"id": "h2", "gen": 2}
for k in V1:
    for hv in (hive1, hive2):
        s = D.session_s(None, hv, {"kind": k}, 0)
        print("   session_s(%s, gen%s) = %s   row session: %s" % (k, hv.get("gen", 1), s, K.session_of(k, D.gen_of(hv))))
chk(K.store_kinds(1) == ("berth",), "store_kinds(1) == (berth,): %s" % (K.store_kinds(1),))
print("   store_kinds(2) =", K.store_kinds(2), " mend_kinds(2) =", K.mend_kinds(2), " staff_sources(2) =", K.staff_sources(2))
chk(K.mend_kinds(1) == ("cradle",), "mend_kinds(1) == (cradle,)")
chk(K.staff_sources(1) == ("berth", "cradle"), "staff_sources(1) == (berth, cradle)")
chk(K.kinds_with_hook("serve") == ("vine",), "kinds_with_hook(serve) == (vine,): %s" % (K.kinds_with_hook("serve"),))
chk(D.CROWNED == ("loom", "dynamo") and K.CROWNED + K.kinds_with_hook("serve") == ("loom", "dynamo", "vine"), "crowned + feeders")
# the staff gate (cantor._rested's old literal: skip if plasma > 0.25 or strain > 0.3 or bone < 0.8)
def old_staff(med):
    return not (med.get("plasma", 0.0) > 0.25 or med.get("strain", 0.0) > 0.3 or med.get("bone", 1.0) < 0.8)
vals = [0.0, 0.2, 0.2499, 0.25, 0.2501, 0.3, 0.3001, 0.79, 0.7999, 0.8, 0.8001, 1.0]
n = 0
for p in vals:
    for s in vals:
        for b in vals:
            med = {"plasma": p, "strain": s, "bone": b}
            n += 1
            if K.rested(med, ("staff",)) != old_staff(med):
                bad.append("staff gate %s" % med); print("BAD  staff gate differs at", med, K.rested(med, ("staff",)), old_staff(med))
for med in ({}, {"plasma": None}, {"bone": None}, {"bone": 0}, {"strain": "x"}):
    try:
        o = old_staff(med)
    except Exception as e:
        o = "raises %s" % type(e).__name__
    print("   staff gate junk %s: new %s old %s" % (med, K.rested(med, ("staff",)), o))
print("   staff gate grid: %d cases" % n)
# the show gate (gallery._rested's old literal with float(x or d))
def old_show(med):
    return (float(med.get("plasma", 0.0) or 0.0) < 0.2 and float(med.get("strain", 0.0) or 0.0) < 0.3
            and float(med.get("hoarse", 0.0) or 0.0) < 0.5 and float(med.get("bone", 1.0) or 1.0) > 0.8)
vals2 = [0.0, 0.1999, 0.2, 0.2001, 0.2999, 0.3, 0.4999, 0.5, 0.5001, 0.7999, 0.8, 0.8001, 1.0]
for p in vals2:
    for s in vals2:
        for h in vals2:
            for b in vals2 + [0, 0.0, None, False]:
                med = {"plasma": p, "strain": s, "hoarse": h, "bone": b}
                if K.rested(med, ("show",)) != old_show(med):
                    bad.append("show gate %s" % med); print("BAD  show gate differs at", med)
                    break
# the exits: frame/cocoon/organ/loom/dynamo marks and the cradle's rested, at the marks
def old_exit(kind, med):
    if kind == "frame" and med.get("plasma", 0.0) >= 0.55: return "drained"
    if kind == "cocoon" and med.get("bone", 1.0) <= 0.72: return "leached"
    if kind == "organ" and med.get("hoarse", 0.0) >= 0.85: return "voiceless"
    if kind in ("loom", "dynamo") and med.get("strain", 0.0) >= 0.85: return "spent"
    if kind == "cradle" and med.get("plasma", 0.0) < 0.12 and med.get("bone", 1.0) > 0.85 and med.get("strain", 0.0) < 0.2 \
            and med.get("hoarse", 0.0) < 0.3 and med.get("hush", 0.0) >= 0.35: return "rested"
    if kind == "echo" and med.get("voice"): return "voice kept"
    return None
def new_exit(kind, med):
    for rule, to, why in K.exit_rules(kind, 1):
        if K.compile_rule(rule)({"med": med, "idx": {}, "rng": None, "taken": None, "ah": {}}):
            return why
    return None
grid = [0.0, 0.11, 0.1199, 0.12, 0.1201, 0.19, 0.2, 0.29, 0.3, 0.34, 0.35, 0.36, 0.54, 0.5499, 0.55, 0.5501, 0.71, 0.72, 0.7201, 0.84, 0.8499, 0.85, 0.8501, 0.86, 1.0]
import itertools, random
rng = random.Random(7)
cnt = 0
for kind in ("frame", "cocoon", "organ", "loom", "dynamo", "cradle", "echo", "memory"):
    for _ in range(4000):
        med = {f: rng.choice(grid) for f in ("plasma", "bone", "strain", "hoarse", "hush")}
        if rng.random() < 0.3: med["voice"] = rng.choice([True, False, 1, 0, "x", None])
        cnt += 1
        if old_exit(kind, med) != new_exit(kind, med):
            bad.append("exit %s %s" % (kind, med)); print("BAD  exit differs", kind, med, old_exit(kind, med), new_exit(kind, med)); break
print("   exits compared on %d seeded women" % cnt)
print("\nRESULT: %d BAD" % len(bad))
