"""Verifier probes (unit) for WP-08's minors filter, hooks.minor_add / _dest / hive_near, with the town watch's real
action classes and stand-in hives: every way a candidate can name a place, edge distances, dead hives, a ctx that
raises, an action that names no place.  Usage (light, from the tree's root): probe_minors.py <tree root>"""
import os
import sys
import types

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    root = os.path.abspath(sys.argv[1])
    sys.path.insert(0, root)
    os.chdir(root)
    from sentient.hollow import devices                       # (the kinds first: the package's own import order)
    from sentient.hollow import hooks as HK
    from sentient.hollow import town_watch as TW
    from sentient.ai import actions as A
    hive = {"id": "h1", "x": 1000.0, "z": 1000.0, "y": 60, "dead": False}
    dead = {"id": "h2", "x": 3000.0, "z": 3000.0, "y": 60, "dead": True}
    H = types.SimpleNamespace(hives={"h1": hive, "h2": dead})
    R = HK._reach(H, hive)
    people = {"in_hive": types.SimpleNamespace(id="a", pos=[1000.0, 60.0, 1010.0]),
              "in_margin": types.SimpleNamespace(id="b", pos=[1000.0 + R + 20.0, 60.0, 1000.0]),
              "town": types.SimpleNamespace(id="c", pos=[1000.0 + R + 30.0, 60.0, 1000.0]),
              "dead_hive": types.SimpleNamespace(id="d", pos=[3000.0, 60.0, 3000.0])}

    class Ctx:
        def npc(self, nid):
            for o in people.values():
                if o.id == nid:
                    return o
            return None

    class BadCtx:
        def npc(self, nid):
            raise RuntimeError("boom")

    minor = types.SimpleNamespace(id="m", age=17.99)
    got = []
    add = HK.minor_add(H, Ctx(), minor, lambda sc, cls, why, **kw: got.append((getattr(cls, "name", cls), kw)))

    def offered(cls, **kw):
        got.clear()
        add(1.0, cls, "x", **kw)
        return bool(got)

    pin = [1000.0, 60.0, 1010.0]
    edge_in = [1000.0 + R + HK.MINOR_PAD - 0.01, 60.0, 1000.0]
    edge_out = [1000.0 + R + HK.MINOR_PAD + 0.01, 60.0, 1000.0]
    cases = [
        ("a rescue at a device in town (never)", TW.HollowFree, {"target": "c"}, False),
        ("a fight with one of them inside the hive", A.Fight, {"target": "a"}, False),
        ("a fight with one of them in town", A.Fight, {"target": "c"}, True),
        ("following someone home who is in the margin", A.Follow, {"target": "b"}, False),
        ("following someone home in town", A.Follow, {"target": "c"}, True),
        ("investigating a place just inside the margin", A.Investigate, {"pos": edge_in}, False),
        ("investigating a place just outside the margin", A.Investigate, {"pos": edge_out}, True),
        ("a search about a place inside", TW.HollowSearch, {"intent": {"data": {"pos": pin}}}, False),
        ("a search whose place is malformed (2 numbers) - nowhere in particular", TW.HollowSearch, {"intent": {"data": {"pos": [1000, 1000]}}}, True),
        ("a curfew walk home inside the margin (always)", TW.HollowCurfew, {"pos": edge_in}, True),
        ("shelter (always)", A.Shelter, {"threat": "a"}, True),
        ("flee (always)", A.Flee, {"threat": "a"}, True),
        ("a guard's watch toward the hive (the town's edge)", TW.HollowWatch, {"toward": [1000.0, 1000.0]}, True),
        ("anything at a dead hive's centre", A.Investigate, {"pos": [3000.0, 60.0, 3000.0]}, True),
        ("an unknown action going inside", types.SimpleNamespace(name="wander_to"), {"pos": pin}, False),
        ("an unknown action with no name going inside", object, {"pos": pin}, False),
    ]
    for tag, cls, kw, want in cases:
        check(offered(cls, **kw) == want, "a youth of 17.99: %s -> %s" % (tag, "offered" if want else "refused"))
    got.clear()
    add2 = HK.minor_add(H, BadCtx(), minor, lambda sc, cls, why, **kw: got.append(cls))
    add2(1.0, A.Fight, "x", target="a")
    check(not got, "a ctx that fails: in doubt, not into a hive (refused)")
    check(HK._adult(types.SimpleNamespace(age=18.0)) and not HK._adult(types.SimpleNamespace(age="x"))
          and not HK._adult(types.SimpleNamespace()), "18.0 is grown; a junk or missing age is not")
    print("%d FAILED" % len(FAILS))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
