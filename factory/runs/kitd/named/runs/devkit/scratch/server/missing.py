"""What each operator makes of a path that is not there (kindspec.compile_rule, run directly)."""
import sys; sys.path.insert(0, "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next")
from sentient.hollow import kindspec as KS
def t(ctx, *cl):
    try: return KS.compile_rule([list(cl)])(ctx)
    except Exception as x: return "%s: %s" % (type(x).__name__, x)
new = {"dev": {"id": "x", "kind": "lung", "st": {}, "proc": {}, "on": True, "occ": [None]}}
print("dev.st.on not there:", {"%s %r" % (op, v): t(new, "dev.st.on", op, v) for op, v in (("is", False), ("is", True), ("==", False), ("!=", True), ("==", 0), ("<", 1), ("<=", 0.0), (">=", 0.0), ("in", (0, False)), ("not in", (1,)))})
print("dev.st.level not there:", {"%s %r" % (op, v): t(new, "dev.st.level", op, v) for op, v in (("<", .3), ("==", 0.0), (">=", 0.0), ("is", False))})
print("dev.proc.stopped not there:", {"%s %r" % (op, v): t(new, "dev.proc.stopped", op, v) for op, v in (("is", True), ("is", False), ("==", False))})
out = {"med": {}, "body": None, "mind": None, "ah": None}
for what, ctx in (("out of the world, ah None", out), ("in it, loose, ah {}", dict(out, ah={})), ("no ah key at all", {"med": {}})):
    print(what + ":", {"%s %s %r" % c: t(ctx, *c) for c in (("ah.t", "==", 0.0), ("ah.t", "<", 5.0), ("ah.end_t", "==", 0.0), ("ah.end_t", ">", 0), ("ah.ease", "is", False), ("ah.ease", "==", None), ("ah.falter", "<", .5), ("med.strain", "<", .3), ("med.strain", "==", 0.0), ("med.bone", ">=", 1.0), ("med.nope", "<", 1.0))})
print("-- one line a family: which operators are True when the thing is not there (value 0 / False / 1)")
OPS = (("is", False), ("is", True), ("==", 0), ("!=", 1), ("in", (0,)), ("not in", (1,)), ("<", 1), ("<=", 0), (">", 0), (">=", 0))
def fam(ctx, path):
    r = {}
    for op, v in OPS:
        x = t(ctx, path, op, v); r["%s %s" % (op, v)] = x
    bad = [k for k, x in r.items() if isinstance(x, str)]
    return "TRUE for " + ", ".join(k for k, x in r.items() if x is True) + (" | refused: " + ", ".join(bad) + " " + r[bad[0]][:80] if bad else "")
empty = {"med": {}, "body": None, "mind": None, "ah": None, "dev": {}, "hive": {}, "taken": {}, "idx": {}, "notes": {}, "now": 0.0, "held_h": 0.0}
for p in ("dev.st.level", "dev.proc.stopped", "dev.p.pace", "dev.tray.salt", "dev.jam", "dev.broken", "dev.on", "dev.fault", "dev.wear", "med.strain", "med.bone", "med.calls", "ah.t", "ah.end_t", "ah.falter", "ah.ease", "body.energy", "mind.fear", "taken.end_t", "taken.sdone", "idx.age", "notes.x", "hive.alert"):
    print("  %-17s %s" % (p, fam(empty, p)))
