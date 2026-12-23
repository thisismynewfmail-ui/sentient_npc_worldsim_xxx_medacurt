"""Verifier round 2 (WP-08): world-free probes of the new helpers - hive_clamp / field_only, mark_glows / band_on /
gaps_now, the snapshot's band and mark, minor_add / hive_near / _dest, the BIRTH and STRIP patterns.
Usage (from a tree's root, through hrun): v2_probe_units.py <tree root>"""
import math
import os
import re
import sys

FAILS = []


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def main():
    root = os.path.abspath(sys.argv[1])
    sys.path.insert(0, root)
    sys.path.insert(0, os.path.join(root, "tests"))
    os.chdir(root)
    from sentient.sim import display_cfg as DC
    from sentient.hollow import dev_cradle as DCR, dev_maw as MW, dev_memory as DM, hooks as HK
    from sentient.life.memory import GAME_DAY

    # ---- hive_clamp / field_only
    junk = [{}, {"arm": float("nan")}, {"arm": float("inf"), "leg": -float("inf")}, {"arm": "1", "hip": [3]}, {"tilt": None},
            {"slack": True}, {"waist": "yes"}, {"arm": 10 ** 30}, dict(DC.DEFAULTS), dict(DC.DEFAULTS, arm=1.0, leg=1.0, hip=45.0,
                                                                                                    tilt=-20.0, slack=0.0, waist=True)]
    bad = []
    for j in junk:
        try:
            cf = DC.clean_cfg(j)[0]
            out, moved = DC.hive_clamp(cf)
            env_ok = all(lo <= out[k] <= hi for k, (lo, hi) in DC.HIVE_ENVELOPE.items()) and out["waist"] is False
            again = DC.hive_clamp(out)[1]
            if not env_ok or again:
                bad.append((j, out, again))
        except Exception as e:
            bad.append((j, repr(e)))
    check(not bad, "hive_clamp: every cleaned cfg lands in the envelope and a second clamp moves nothing (%s)" % bad[:2])
    raw_bad = []
    for j in junk:                                  # (hive_clamp on an UNcleaned dict: what _take/_apply_cfg never pass, but robust?)
        try:
            out = DC.hive_clamp(dict(j))[0]
            if not all(isinstance(out[k], float) and lo <= out[k] <= hi for k, (lo, hi) in DC.HIVE_ENVELOPE.items()):
                raw_bad.append((j, out))
        except Exception as e:
            raw_bad.append((j, repr(e)))
    check(not raw_bad, "hive_clamp on a raw dict still yields envelope floats (%s)" % raw_bad[:2])
    keep, refused = DC.field_only({"arm": 1.0, "color": "#ffffff", "face": 3.0, "zzz": 1, "light": 0.2})
    check(set(keep) == {"color", "light"} and set(refused) == {"arm", "face"}, "field_only: keeps the field's look, refuses the rest (%s %s)" % (keep, refused))
    check(DC.field_only(None) == ({}, []) and DC.field_only([("arm", 1)]) == ({}, []), "field_only: non-dicts are nothing")
    check(set(DC.FIELD_KEYS) == {"color", "field", "glow", "veil", "pulse", "sparks", "hum", "scan", "light"} and
          set(DC.FIELD_KEYS) <= set(DC.KEYS), "FIELD_KEYS are exactly the audit's nine")
    env = DC.HIVE_ENVELOPE
    check(env["arm"][1] <= 0.2 and env["leg"][1] <= 0.08 and env["hip"][1] <= 8.0 and env["tilt"] == (0.0, 0.0),
          "the envelope is inside the audit's (arm <= 0.2, leg <= 0.08, hip <= 8, tilt 0): %s" % env)
    # the gallery's own taste lies inside the envelope (gallery.variation's ranges)
    try:
        from sentient.hollow import gallery as G
        src = open(G.__file__).read()
        print("     (gallery.py mentions:", re.findall(r'"(arm|leg|hip|slack|tilt)":\s*[^,}]+', src)[:12], ")")
    except Exception as e:
        print("     (gallery import failed: %r)" % e)

    # ---- mark_glows / band_on / gaps_now
    now = 1.0e6
    cases = [({"med": {"mark": True}, "taken": {"hive": "h"}}, True), ({"med": {"mark": 1}, "taken": {"hive": "h"}}, True),
             ({"med": {"mark": "glyph"}, "taken": {"hive": "h"}}, False), ({"med": {"mark": "scar"}, "taken": {"hive": "h"}}, False),
             ({"med": {"mark": True}, "was_taken": {"back": now - 2.99 * GAME_DAY}}, True),
             ({"med": {"mark": True}, "was_taken": {"back": now - 3.0 * GAME_DAY}}, False),
             ({"med": {"mark": True}, "was_taken": {"back": "x"}}, False), ({"med": {"mark": True}, "was_taken": {"back": None}}, False),
             ({"med": {"mark": True}, "was_taken": {"back": float("nan")}}, False), ({"med": {"mark": True}, "was_taken": None}, False),
             ({"med": {"mark": True}, "taken": True}, False), ({"med": None}, False), ({}, False), (None, False), ("x", False),
             ({"med": {"mark": True}, "was_taken": {"back": now + 100 * GAME_DAY}}, None)]
    got = []
    for d, want in cases:
        try:
            g = DCR.mark_glows(d, now)
        except Exception as e:
            g = "EXC %r" % e
        got.append((d, want, g))
    check(all(w is None or g == w for d, w, g in got), "mark_glows: the table (%s)" % [(d, w, g) for d, w, g in got if w is not None and g != w][:4])
    fut = [g for d, w, g in got if w is None]
    print("     note: a glyph whose release time lies 100 days in the FUTURE (a corrupt record) glows: %s" % fut)
    bo = [MW.band_on({"med": {"band": "h/1"}, "taken": {"hive": "h"}}), MW.band_on({"med": {"band": "h/1"}}),
          MW.band_on({"med": {"band": ""}, "taken": {}}), MW.band_on({"med": {"band": "h/1"}, "taken": True}), MW.band_on(None),
          MW.band_on({"med": "x"})]
    check(bo == [True, False, False, False, False, False], "band_on: only while taken (a dict) and med.band set (%s)" % bo)
    med = {"memgap": [{"who": "a", "until": now + 1}, {"who": "b", "until": now + 5 * GAME_DAY}, {"who": "c", "until": now + 5 * GAME_DAY + 1},
                      {"who": "d", "until": now}, {"who": "e", "until": "x"}, "junk", {"who": "f"}, {"who": "g", "until": float("nan")},
                      {"who": "h", "until": float("inf")}]}
    try:
        g = [x["who"] for x in DM.gaps_now(med, now)]
    except Exception as e:
        g = "EXC %r" % e
    check(g == ["a", "b"], "gaps_now: only the missing ones, never past five days, junk ignored (%s)" % g)
    check(DM.gaps_now(None, now) == [] and DM.gaps_now({"memgap": "x"}, now) == [], "gaps_now: no med, junk memgap -> []")

    # ---- the snapshot's band and mark (a fake mgr and n)
    class Mgr:
        def __init__(s_, t):
            s_.t = t
        def now(s_):
            return s_.t

    class N:
        def __init__(s_, d):
            s_.d = d
            s_.id = "x"
            s_.alive = True
    snaps = []
    for d in ({"med": {"band": "h/x", "mark": True}, "taken": {"hive": "h"}},
              {"med": {"band": "h/x"}, "was_taken": {"back": now - 1}},
              {"med": {"mark": "scar"}, "was_taken": {"back": now - 1}},
              {"med": {"mark": True}, "was_taken": {"back": now - 1}},
              {"med": {"mark": 2}, "taken": {"hive": "h"}}):
        e = {}
        try:
            HK.snapshot(Mgr(now), N(d), e)
        except Exception as ex:
            e = {"EXC": repr(ex)[:80]}
        snaps.append({k: e.get(k) for k in ("band", "mark", "EXC") if k in e})
    print("     snapshots:", snaps)
    check(snaps[0] == {"band": 1, "mark": 1} and snaps[1] == {} and snaps[2] == {} and snaps[3] == {"mark": 1}
          and snaps[4].get("mark") in (None, 1) and all(s_.get("mark") != 2 for s_ in snaps),
          "snapshot: band 1 only while hers, mark 1 only while it glows, never 2 (%s)" % snaps)

    # ---- minor_add / hive_near / _dest (a fake H and ctx)
    class Cls:
        def __init__(s_, name):
            s_.name = name

    class Who:
        def __init__(s_, pos):
            s_.pos = pos

    class Ctx:
        def __init__(s_, people):
            s_.people = people
        def npc(s_, i):
            return s_.people.get(i)

    class H_:
        pass
    H = H_()
    H.hives = {"h1": {"id": "h1", "x": 0.0, "z": 0.0, "y": 60, "r": 44.0}, "dead": {"id": "dead", "x": 1000.0, "z": 0.0, "dead": True},
               "bad": {"id": "bad"}}
    reach = HK._reach(H, H.hives["h1"])
    pad = HK.MINOR_PAD
    inside, margin, edge, out_ = [10, 60, 0], [reach + pad - 1, 60, 0], [reach + pad + 0.5, 60, 0], [500, 60, 0]
    ctx = Ctx({"alien_in": Who(inside), "victim_out": Who(out_)})
    seen = []

    def add(score, cls, why, **kw):
        seen.append(cls.name)

    class Kid:
        age = 17.99
        id = "k"
    a = HK.minor_add(H, ctx, Kid(), add)
    a(1, Cls("hollow_free"), "x", target="victim_out")
    a(1, Cls("investigate"), "x", pos=inside)
    a(1, Cls("investigate"), "x", pos=margin)
    a(1, Cls("investigate"), "x", pos=edge)
    a(1, Cls("fight"), "x", target="alien_in")
    a(1, Cls("follow"), "x", target="victim_out", dist=2.4)
    a(1, Cls("hollow_search"), "x", intent={"data": {"pos": margin}})
    a(1, Cls("hollow_search"), "x", intent={"data": {"pos": out_}})
    a(1, Cls("hollow_watch"), "x", toward=[0.0, 0.0])
    a(1, Cls("shelter"), "x", threat=None)
    a(1, Cls("hollow_curfew"), "x", pos=margin)
    a(1, Cls("investigate"), "x", pos={"x": 0})            # (a pos that is not a list: nowhere in particular)
    a(1, Cls("investigate"), "x", pos=[float("nan"), 60, float("nan")])
    print("     minor saw:", seen)
    check(seen == ["investigate", "follow", "hollow_search", "hollow_watch", "shelter", "hollow_curfew", "investigate", "investigate"],
          "minor_add: no rescue, nothing inside or in the margin; the edge, the town, the watch at the town's edge, shelter, curfew pass (%s)" % seen)
    check(HK.hive_near(H, inside) is H.hives["h1"] and HK.hive_near(H, margin) is H.hives["h1"] and HK.hive_near(H, edge) is None
          and HK.hive_near(H, [1000, 0, 0]) is None, "hive_near: reach + pad, dead hives and junk hives skipped")

    class Adult:
        age = 18.0
    class Str:
        age = "17"
    class NoAge:
        pass
    check(HK._adult(Adult()) and not HK._adult(Kid()) and not HK._adult(Str()) and not HK._adult(NoAge()),
          "_adult: 18 and over only; a junk or missing age is not an adult")

    # ---- the BIRTH and STRIP patterns (tests/test_hollow_lines.py)
    import test_hollow_lines as TL
    more = ["she will give birth soon", "she gives birth", "she had given birth", "birth pangs", "she was in labour with her son",
            "the babe she carried", "she bore him a son", "she bore twins", "bore three children", "she was pregnant", "great with child",
            "nursing her babe", "a newborn at her breast"]
    hits = {x: bool(TL.BIRTH.search(x)) for x in more}
    print("     BIRTH on more phrasings:", hits)
    check(all(TL.BIRTH.search(x) for x in ("childbirth", "gave birth", "birthing", "bore a child", "bore her child", "midwife")),
          "BIRTH: the audit's five phrases are caught")
    return 1 if FAILS else 0


if __name__ == "__main__":
    rc = main()
    print("%d FAILED" % len(FAILS))
    for f in FAILS:
        print("  FAILED: " + f)
    sys.exit(rc)
