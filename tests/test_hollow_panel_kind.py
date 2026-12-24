"""One kind's panel, judged on its own in well under two minutes - what every device builder runs, and what the plain run
does for every live kind.

    python tests/test_hollow_panel_kind.py                      every live kind, one after another
    python tests/test_hollow_panel_kind.py --kind frame[,maw]   these; `tests/test_hollow_panel.py --kind frame` is the same
      --not-live       allow a kind whose KindSpec row is not live yet (with no --kind: every such kind with a table)
      --kind demo      the worked example, tests/test_hollow_panel_demo.py (every widget type the engine knows)
      --walks 30       walks of the invariants; --only table,verbs   these sections; --dump DIR   its open messages, as JSON

Sections: table (it has one), verbs (the KindSpec row has exactly the table's verbs and effects; every declared verb acted once
by the real door, somebody in every place, its alarm, record and log printed - a way out or a dial never offered is a fault,
unless the kind's own file brings its moment on and test_hollow_kind.py acts it -; the hive's levers and junk refused; a creative player raises nothing), words, size (spec, live message, CPU of a pass), pure (no
hook the panel reads with writes anything), offers (exactly the enabled verbs in view), walks and prefix (the invariants),
uexp (exposure against an hour of tick), care (every verb against its twin), browser (the real devpanel.js in Node: every
widget drawn, every control pressed, what it sends judged by the server's own check).  It drives the two suites' own functions
(test_hollow_panel.py, test_hollow_controls_fuzz.py), never copies of them.  FUZZ_SEED fixes the walks' seed.

Python: PYTHONDONTWRITEBYTECODE=1 python3 -B (never -I); nothing is written into the repository.
"""
import argparse
import collections
import copy
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AP = argparse.ArgumentParser()
AP.add_argument("--kind", "--kinds", default="", dest="kind")
AP.add_argument("--not-live", action="store_true", dest="not_live")
AP.add_argument("--walks", type=int, default=30)
AP.add_argument("--only", default="")
AP.add_argument("--dump", default="")
A = AP.parse_args(None if __name__ == "__main__" else [])      # (imported by a suite: the defaults)
sys.argv = sys.argv[:1]                                     # (the suites read sys.argv at import)
sys.dont_write_bytecode = True
sys.path[:0] = [ROOT, os.path.join(ROOT, "tests")]

import hollowstand as HS                                    # noqa: E402
import test_hollow_controls_fuzz as FZ                      # noqa: E402
import test_hollow_panel as TP                              # noqa: E402  (registers its stand-in kinds, all tk_)
from sentient.core import errors                            # noqa: E402
from sentient.hollow import devices as DV                   # noqa: E402
from sentient.hollow import kindspec as KS                  # noqa: E402
from sentient.hollow import panel as P                      # noqa: E402
from sentient.hollow import panel_math as PM                # noqa: E402
from sentient.hollow import panel_text as T                 # noqa: E402
from sentient.items import items as I                       # noqa: E402

GH = PM.GAME_HOUR
FAILS = []
KIND = ""                                                   # the kind under judgement
PACK = ("hive_sigil", "iron_knife", "chitin_plate", "bread")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def world(fill=True, seed=7, pack=(), warm=0.0):
    """The fuzz suite's stand-in hive (a v2 ledger, a witness device), our device in it, the player beside it with a pack."""
    W = FZ.Walker(KIND, seed)
    if not fill:
        for slot, nid in enumerate(list(W.dev["occ"])):
            if nid:
                W.H.devices.free_slot_by(W.hive, W.dev, slot, "hive", None)
    for key in pack:
        W.H.s.player.inv.add(I.make(key, 1))
    nid = next((o for o in W.dev["occ"] if o), None)
    W.hive.setdefault("census", {})["b1"] = {"nid": nid, "name": "Abbie Test", "deck": 1, "dev": W.dev["id"], "pos": [0.5, 60, 0.5], "t": W.H.now() - 60.0}
    W.name = (W.H.name_of(nid) if nid else None) or "Abbie Test"
    if warm:
        W.advance(warm)
        if fill:
            seat(W)
    crown(W)
    return W


def crown(W):
    """Who sits in a crowned machine in the world wears the hive's crown (the hive puts nobody in one without it): its
    release takes the crown off her as a step of its own, which a bare head would never be offered."""
    if KIND in KS.CROWNED:
        for nid in W.dev["occ"]:
            n = W.H.s.npcs.active.get(nid) if nid else None
            if n is not None and not n.d.get("crown"):
                n.d["crown"] = {"hive": W.hive["id"], "by": "a1", "t": W.H.now(), "grip": 0.85, "will": 0.0}


def seat(W):
    """Every place her session's end left empty taken again (a short session is over before the warm-up is): what a
    filled hive is asked about is judged with somebody in it."""
    H, dev = W.H, W.dev
    for slot in range(dev["slots"] if getattr(DV.KINDS[KIND], "holds", True) else 0):
        if not dev["occ"][slot]:
            w = HS.woman(H, "%s_v%d" % (KIND[:6], slot), seed=slot + 31, age=30.0)
            FZ.hold_with_clock(H, W.hive, dev, w, slot, in_world=(slot == 0))
            W.women.append(w.id)
            if slot == 0:
                W.hive["census"]["b1"]["nid"], W.name = w.id, H.name_of(w.id) or W.name


# ------------------------------------------------------------------------------------------------------------- the table
def table(W):
    """The table a kind's panel runs on: its own, or the framework's fallback of a kind without one."""
    return P.kind_of(W.dev, W.H, W.hive)[1]


def sec_table(k):
    C = table(world())
    live = KIND in KS.live_kinds()
    if not check(live or not C.legacy, "%s has a panel table of its own (`controls = P.Controls(...)` in its class; class from %s)"
                 % (KIND, type(k).__module__)):
        return None, None
    if C.legacy:
        print("     (a live kind still on the framework's fallback panel: that is what is judged)")
    S = P.struct(C, k.slots if C.holds else 0, None)
    types = collections.Counter(e.wd["type"] for e in S.index.values())
    types.update({"section": sum(1 for t in S.public["tabs"] for w in t["kids"] if w["type"] == "section")})
    print("     tabs %s, sig %s, %d widgets: %s" % (list(S.tabs), S.sig, sum(types.values()), dict(sorted(types.items()))))
    if KIND == "demo":
        miss = [t for t in P.TYPES if not types.get(t)]
        check(not miss, "the demo uses every widget type the engine knows (%d; missing %s)" % (len(P.TYPES), miss))
    print("     verbs: %s" % {c: sorted(v for v, x in C.classes.items() if x == c) for c in sorted(set(C.classes.values()))})
    print("     effects: %s" % C.effects)
    return C, S


# --------------------------------------------------------------------------------------------- every verb, by the real door
ORDER = {"care": 0, "loot": 1, "sabotage": 2, "release": 3}


def before(C, want):
    """The verbs a wanted one may wait for: every step before it in a sequence, and the input verbs of the locks (a `when` may
    ask for an open one).  A new world starts from the beginning, so they are driven again with it."""
    out = set()
    while True:
        more = {st.v for sq in C.seqs.values() for i, sp in enumerate(sq.steps) if sp.v in want | out for st in sq.steps[:i] if st.v and not st.auto}
        if more <= out:
            own = {C.locks[C.verbs[v].opens].verb for v in want if v in C.verbs and C.verbs[v].opens}     # (a sigil needs its lock still shut)
            return (out | set(C.lock_by_verb) - own) - want
        out |= more


def drive(W, want, rounds=40):
    """Every offer of every place and tab acted on, round after round, the right answer given: {verb or dial.name: (code,
    text, place, tab, the alarm it raised, its record, its log lines)}.  The verbs a wanted one waits for are driven at every
    place, the wanted ones until each has answered ok once."""
    H, hive, dev, C = W.H, W.hive, W.dev, table(W)
    conn, got = FZ.Conn("drive"), {}
    helpers, helped = before(C, want), set()
    for _ in range(rounds):
        moved = False
        for place in (range(dev["slots"]) if C.holds else [None]):
            for tab in FZ.tabs_of(W, dev):
                ent = FZ.view(W, conn, dev, place, tab)
                if tab == "find" and C.find:
                    H.s.tick_n += 40
                    H.devices.on_message(conn, {"t": "hdev_find", "pos": list(dev["a"]), "q": W.name[:3], "by": "name", "page": 0, "rid": 1})
                    ent = FZ.offers(W, conn)
                todo = []
                for (v, pl), ao in ent.items():
                    todo += [("dial." + p, v, pl, p) for p in ao.data] if ao.kind == "dials" else [(v, v, pl, None)]
                for name, v, pl, p in sorted(todo, key=lambda x: (ORDER.get(C.classes.get(x[1]), 9), str(x))):
                    ao = FZ.offers(W, conn).get((v, pl))
                    if ao is None or name not in want | helpers or (p is not None and p not in ao.data):
                        continue
                    if (name, pl) in helped if name in helpers else got.get(name, ("",))[0] == "ok":
                        continue
                    if p is not None:
                        cur = P.dial(dev, p, pl)
                        lo, hi = ao.data[p][0], ao.data[p][1]
                        arg = [p, lo if abs(hi - cur) < abs(lo - cur) else hi]
                    else:
                        arg = FZ.right_arg(W, dev, v, pl, ao)
                    al0, n0 = hive["alarm"], len(H.devices.logs.get(dev["id"]) or ())
                    r = FZ.act(W, conn, dev, v, pl, ao, arg, 5) or {}
                    log = [e["text"] for e in list(H.devices.logs.get(dev["id"]) or ())[n0:]]
                    if name in helpers:
                        if r.get("ok"):
                            helped.add((name, pl))
                            moved = True
                    else:
                        got[name] = (r.get("code"), r.get("text"), pl, tab, round(hive["alarm"] - al0, 3), copy.deepcopy((dev.get("sab") or {}).get(v)), log)
                        moved = True
                    FZ.view(W, conn, dev, place, tab)
        if want <= {v for v, g in got.items() if g[0] == "ok"} or not moved and _ > 6:
            break
        W.advance(6.0)
    return got


def row_differs(C):
    """What the kind's KindSpec row says of verbs and effects against its table's: {field: {name: (row, table)}}.  The row is
    read for the service chore, the runner's effects, the dump: an entry it lacks is lost there without a word."""
    row, out = KS.SPECS.get(KIND), {}
    for f, mine in (("verbs", C.classes), ("effects", C.effects)):
        his = (row or {}).get(f) or {}
        d = {v: (his.get(v), mine.get(v)) for v in sorted(set(his) | set(mine)) if his.get(v) != mine.get(v)}
        if row is not None and d:
            out[f] = d
    return out


def own_moments():
    """The verbs the kind's own file (tests/kinds/<kind>.py) knows how to bring on: the "verb:<v>" of its REACH.  The
    per-kind runner acts each of them (tests/test_hollow_kind.py, U6) and fails the one that is not offered even so."""
    if not os.path.exists(os.path.join(ROOT, "tests", "kinds", KIND + ".py")):
        return set()
    return {x[5:] for x in getattr(importlib.import_module("kinds." + KIND), "REACH", None) or {} if x.startswith("verb:")}


def reasons(W, k, C, want):
    """Why each wanted verb or dial is not offered now, where it could be: {name: [the player's words, None: it is]}.  A
    verb of a place is asked of the taken places only."""
    out, dev = {}, W.dev
    for v in want:
        dl = C.dials[v[5:]] if v.startswith("dial.") else None
        vb = C.verbs.get(v) if dl is None else None
        if dl is None and (vb is None or vb.on == "row"):       # (a find row's verb is asked of its row: drive() searches for her)
            continue
        for pl in (range(dev["slots"]) if (dl or vb).on in ("slot", "pair") else [None]):
            if pl is not None and not dev["occ"][pl]:
                continue
            c = P.Ctx(W.H, W.hive, dev, k, C, pl, W.H.devices)
            if dl is not None:
                why = P._v_dial(c, types.SimpleNamespace(ref=dl.p))["why"]
            else:
                why = P.why_not(c, vb, pl)
                if why is None and v in C.step_verbs and not P._placed_alone(C, c, v):
                    why = P._step_ready(c, C, v, pl)
            out.setdefault(v, []).append(why)
    return out


def sec_verbs(k, C):
    if C.legacy:                                             # (no table: the panel is made from the v1 hooks, the row from its file)
        row = (KS.SPECS.get(KIND) or {}).get("verbs") or {}
        other = {v: (c, C.classes.get(v)) for v, c in row.items() if C.classes.get(v) != c}
        check(not other, "its KindSpec row names no verb its panel gives another class, or has not {verb: (row, panel)} (%s)" % other)
    else:
        other = row_differs(C)
        check(not other, "its KindSpec row has exactly its table's verbs and effects {name: (row, table)} (%s)" % (other or "the same"))
    want = {v for v, c in C.classes.items() if c in P.VERB_CLASSES and v != "dial"} | {"dial." + p for p in C.dials}
    cls = lambda v: C.classes[v.split(".")[0]]
    done, whys, moments = {}, {}, own_moments()
    for fill, warm in ((True, 0.0), (True, 60.0), (False, 60.0), (True, 60.0), (True, 6 * GH), (False, 12 * GH)):
        # (just filled; a filled device at work; an empty one - the overload, the trap stops -; a filled one again; both after
        # hours of work.  A filled one has somebody in it when it is asked: seat())
        left = want - {v for v, g in done.items() if g[0] == "ok"}
        if left:
            W = world(fill=fill, seed=11 + len(done), pack=PACK, warm=warm)
            for v, r in reasons(W, k, C, left).items():
                whys.setdefault(v, []).extend(r)
            for v, g in drive(W, left).items():
                if v not in done or done[v][0] != "ok":
                    done[v] = g
            for v, r in reasons(W, k, C, left - set(done)).items():
                whys.setdefault(v, []).extend(r)
    for v in sorted(want, key=lambda x: (cls(x), x)):
        g = done.get(v)
        if g is None:
            # its moment never came in the stand-in hive.  Allowed and still not in view: no control anywhere offers it.  Else a
            # verb whose moment the kind's own file brings on is judged there; without one a way out, a dial or a verb nobody
            # could even ask about is a fault, and a care, loot or sabotage verb is named with the reason the player would read
            said = whys.get(v, ())
            why = repr(said[-1]) if said else "no row of a find, no place ever taken"
            if None in said:
                check(False, "%-8s %-9s its `when` allows it, and no control in any tab offers it" % (cls(v), v))
            elif v in moments:
                print("note  %-8s %-9s NOT JUDGED here (%s): test_hollow_kind.py --kind %s --only U6 acts it (REACH)" % (cls(v), v, why, KIND))
            elif cls(v) == "release" or v.startswith("dial.") or not said:
                check(False, "%-8s %-9s never offered, just put in or after hours (%s), and tests/kinds/%s.py has no REACH[%r]" % (
                    cls(v), v, why, KIND, "verb:" + v))
            else:
                print("note  %-8s %-9s NOT JUDGED: never offered here (%s): act it in the kind's own suite" % (cls(v), v, why))
            continue
        code, text, pl, tab, al, sab, log = g
        rec = "" if not sab else "; record lv %s fx %s%s" % (sab.get("lv"), sab.get("fx"), " until +%.0f s" % (sab["until"] - sab["t"]) if sab.get("until") else "")
        check(code == "ok", "%-8s %-9s at %s in %-7s -> %s %r%s%s%s" % (cls(v), v, pl, tab, code, text, "; alarm +%.2f" % al if al > 0 else "", rec,
                                                                         "; log %s" % log if log else ""))
    # nothing else gets in
    W = world(pack=PACK)
    conn = FZ.Conn("junk")
    before, codes = FZ.records(W), []
    FZ.view(W, conn, W.dev, 0, "held")
    before = FZ.records(W)
    for v in ("start", "restart", "retune", "draw", "faster", "", None, 7) + tuple(getattr(getattr(C.cls, "controls", None), "hive_verbs", ())):
        codes.append((FZ.go(W, conn, t="hdev_act", pos=list(W.dev["a"]), a=v, slot=0, rid=1) or {}).get("code"))
    check(set(codes) == {"refused"} and FZ.records(W) == before, "the hive's levers and junk verbs are refused and change nothing (%s)" % collections.Counter(codes))
    # a creative player: the effect without a sound - someone in it, then nobody (a sabotage may wait for that).  The alarm is
    # each act's own (drive measures it round the act): a captive's cry, a voice that breaks, may raise the hive meanwhile
    quiet = {v for v, c in C.classes.items() if c == "sabotage" and v not in ("ov_open", "ov_push")}
    got, sab = {}, {}
    for fill in (True, False):
        W = world(fill=fill, pack=PACK)
        W.H.s.player.gamemode = "creative"
        got.update(drive(W, quiet - set(got), rounds=12))
        sab.update(W.dev.get("sab") or {})
    check(not [v for v, g in got.items() if g[4] > 0] and not sab, "a creative (unseen) player: %d of %d sabotages answered %s, no alarm, "
          "no record" % (len(got), len(quiet), collections.Counter(g[0] for g in got.values())))


# ----------------------------------------------------------------------------------------------------- words, size, time, offers
def player_strings(C, S, W, dev):
    out = []

    def walk(o):
        if isinstance(o, str):
            out.append(o)
        elif isinstance(o, dict):
            for kk, v in o.items():
                if kk not in ("w", "type", "src", "a", "k", "p", "s", "l", "id", "icon", "scope", "cls", "ltype", "layout", "words", "res", "shape", "proj",
                              "unit", "fmt", "confirm"):
                    walk(v)
        elif isinstance(o, (list, tuple)):
            for v in o:
                walk(v)
    walk(S.public)
    out.extend(list(C.presets) + list(C.logs.values()))
    out.extend(v for (kd, _), v in list(T.DONE.items()) + list(T.LOG.items()) if kd == KIND)
    conn = FZ.Conn("words")
    for f in range(max(1, dev["slots"])):
        for tab in S.tabs:
            H = W.H
            H.devices.on_message(conn, {"t": "hdev_open", "pos": list(dev["a"]), "focus": f, "tab": tab})
            m = [x for c, x in H.s.sent if c is conn and x.get("t") == "hdev_open"][-1]
            walk(m["vals"])
            walk([m["label"], m["describe"], (m["alien"] or {}).get("tr")])
    return out


def sec_words(k, C, S):
    import test_hollow as TH
    import test_hollow_captive_mind as TC
    import test_hollow_lines as TL
    rx = [("prefix", re.compile(r"\b(?:%s)\w*" % "|".join(re.escape(w) for w in sorted(TH.FORBIDDEN, key=len, reverse=True)), re.I)),
          ("whole word", re.compile(r"\b(?:%s)\b" % "|".join(re.escape(w) for w in sorted(TL.SEXUAL, key=len, reverse=True)), re.I)),
          ("captive", TC.FORBIDDEN), ("birth", re.compile(r"childbirth|gave birth|birthing|midwi", re.I)),
          ("caul, womb", re.compile(r"caul(?!dron|k)|womb(?!at)", re.I)), ("strip", re.compile(r"\bstrip(?:s|ped|ping|per|pers)?\b", re.I))]
    W = world()
    strings = player_strings(C, S, W, W.dev)
    hits = [(nm, s) for s in strings for nm, r in rx if r.search(s)]
    check(not hits, "I-WORDS: %d strings of the panel pass the content scans %s" % (len(strings), hits[:4]))


def sec_size(k, C, S):
    W = world(pack=PACK)
    H, hive, dev = W.H, W.hive, W.dev
    conn = FZ.Conn("size")
    worst, dash = (0, ""), {}
    for tab in S.tabs:
        n0 = len(H.s.sent)
        H.devices.on_message(conn, {"t": "hdev_open", "pos": list(dev["a"]), "focus": 0, "tab": tab})
        m = [x for c, x in H.s.sent[n0:] if x.get("t") == "hdev_open"][-1]
        n = len(json.dumps(m, separators=(",", ":")))
        worst = max(worst, (n, tab))
        dash[tab] = [w for w in S.view[tab] if m["vals"].get(w) is None and S.index[w].kind == "src"]
        if A.dump:
            os.makedirs(A.dump, exist_ok=True)
            json.dump(m, open(os.path.join(A.dump, "%s_%s.json" % (KIND, tab)), "w"))
    check(worst[0] <= P.SPEC_MAX, "spec size: %d bytes at most (%s tab, every place occupied) <= %d" % (worst + (P.SPEC_MAX,)))
    print("     widgets whose value is None now (a dash): %s" % {t: x for t, x in dash.items() if x})
    ms, calls, vals0, budget, pace = {}, [0], type(k).vals, P.values_budget(dev["slots"]), HS.Pace(4)
    for tab in S.tabs:
        pace.tick()                                              # (CPU time beside a fixed piece of work: the machine is shared)
        best = TP.pass_ms(lambda: P.values(H, hive, dev, 0, tab, H.devices), budget)
        type(k).vals = lambda self, *a: (calls.__setitem__(0, calls[0] + 1), vals0(self, *a))[1]
        try:
            calls[0] = 0
            P.values(H, hive, dev, 0, tab, H.devices)
        finally:
            if "vals" in vars(type(k)) and vals0 is not DV.Kind.vals:
                type(k).vals = vals0
            else:
                del type(k).vals
        ms[tab] = (round(best, 3), calls[0])
    check(max(x[0] for x in ms.values()) <= pace.bound(budget), "values: a pass <= %.2f ms of CPU (%d places) on a quiet machine, this one %.2f times as "
          "slow; {tab: (ms, how often vals() ran)} %s" % (budget, dev["slots"], pace.slow(), ms))
    FZ.view(W, conn, dev, 0, "machine" if "machine" in S.tabs else S.tabs[0])
    for tab in ("held", "machine"):
        if tab not in S.tabs:
            continue
        FZ.view(W, conn, dev, 0, tab)
        W.advance(5.0)
        lv = [x for c, x in H.s.sent if c is conn and x.get("t") == "hdev_live"]
        n = len(json.dumps(lv[-1], separators=(",", ":"))) if lv else 0
        check(n <= P.LIVE_MAX, "live: the message after 5 s, %s tab: %d bytes <= %d" % (tab, n, P.LIVE_MAX))


def _all_state(W):
    """Everything a reading could have written: the hive with its devices, every woman's record, body and index row, the
    player's pack; the vals' own memory is none of it."""
    H = W.H
    return copy.deepcopy({"hive": W.hive, "npcs": {i: n.d for i, n in H.s.npcs.active.items()}, "index": dict(H.s.npcs.index),
                          "body": {i: FZ.body_need(n.body) for i, n in H.s.npcs.active.items()},
                          "pack": H.s.player.inv.slots})


def _differ(a, b, at="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for x in sorted(set(a) | set(b), key=str):
            if x not in a or x not in b:
                out.append("%s.%s %s" % (at, x, "written" if x not in a else "removed"))
            else:
                _differ(a[x], b[x], "%s.%s" % (at, x), out)
    elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _differ(x, y, "%s[%d]" % (at, i), out)
    elif a != b and not (a != a and b != b):
        out.append("%s %r -> %r" % (at, a, b))
    return out


def sec_pure(k, C, S):
    """The hooks the panel READS with must write nothing: they run at every look, some places not at all."""
    bad = {}

    def look(what, W, fn):
        a = _all_state(W)
        try:
            fn()
        except Exception as e:
            bad.setdefault(what, "%s: %s" % (type(e).__name__, e))
        d = _differ(a, _all_state(W))
        if d:
            bad.setdefault(what, "; ".join(d[:2]))
    for fill in (True, False):
        W = world(fill=fill, pack=PACK, warm=30.0)
        H, hive, dev = W.H, W.hive, W.dev
        npcs = H.s.npcs
        for slot in list(range(dev["slots"])) + [None]:
            nid = dev["occ"][slot] if slot is not None else None
            n, sm = npcs.active.get(nid) if nid else None, (npcs.index.get(nid) or {}) if nid else {}
            look("vals", W, lambda: k.vals(H, hive, dev, slot, n, sm))
            if nid:
                look("exposure", W, lambda: k.exposure(H, hive, dev, slot, n, sm))
                look("exit_t", W, lambda: k.exit_t(H, hive, dev, slot, n, sm))
            for v, vb in C.verbs.items():
                if (vb.on in ("slot", "pair")) == (slot is not None) and vb.on != "row":
                    look("when of %s" % v, W, lambda: vb.when and vb.when(P.Ctx(H, hive, dev, k, C, slot, H.devices)))
        look("lamp", W, lambda: k.lamp(H, hive, dev))
        for slot in range(max(1, dev["slots"])):
            for tab in S.tabs:
                look("a source of tab %s" % tab, W, lambda: P.values(H, hive, dev, slot, tab, H.devices))
    check(not bad, "pure: vals, when, exposure, exit_t, lamp and every source write nothing (%s)" % (bad or "none does"))


def sec_offers(k, C, S):
    views, bad, dead, empty = 0, 0, set(), set()
    for fill in (True, False):
        W = world(fill=fill, pack=PACK)
        dev, conn = W.dev, FZ.Conn("off")
        for place in (range(dev["slots"]) if C.holds else [None]):
            for tab in S.tabs:
                n0 = len(W.H.s.sent)
                W.H.devices.on_message(conn, {"t": "hdev_open", "pos": list(dev["a"]), "focus": place, "tab": tab})
                m = [x for c, x in W.H.s.sent[n0:] if x.get("t") == "hdev_open"][-1]
                got, want = set(FZ.offers(W, conn)), TP._want(C, S, m)
                views += 1
                for (v, pl) in sorted(want - got, key=str):   # (a lock's value says nothing of its verb's `when`: it LOOKS usable)
                    if v in C.lock_by_verb and P.why_not(P.Ctx(W.H, W.hive, dev, k, C, pl, W.H.devices), C.verbs[v], pl):
                        (empty if pl is not None and not dev["occ"][pl] else dead).add((v, pl))
                        want.discard((v, pl))
                if got != want:
                    bad += 1
                    print("     %s/%s: offered %s, enabled %s" % (place, tab, sorted(got - want, key=str), sorted(want - got, key=str)))
    check(not bad, "I-GUARD offers: exactly the enabled verbs in view, in %d views (%d differ)" % (views, bad))
    if empty:
        print("     known: a lock per place answers \"shut\" at an EMPTY place while its verb is refused: %s" % sorted(empty, key=str))
    check(not dead, "no lock is drawn as usable while its verb is refused (a lock has no words for a `when`: let do_<verb> return the "
          "reason) %s" % sorted(dead, key=str))


# ----------------------------------------------------------------------------------------------------------- the invariants
def sec_walks(k):
    stats, bad = collections.Counter(), []
    seed = FZ.run_seed(KIND)
    for i in range(A.walks):
        bad += FZ.walk(KIND, seed + i, FZ.STEPS, stats)
    check(not bad, "I-MS I-RX I-GUARD I-QUIET I-TRAP I-OUT MONOTONE: %d walks of %d steps, seed %d: %s" % (A.walks, FZ.STEPS, seed, bad[:3] or dict(stats)))


def sec_prefix(k, C):
    if any(sq.cls == "release" and sq.on == "slot" for sq in C.seqs.values()):
        FZ.sec_prefix([KIND])
    elif C.holds:
        W = world()
        check(FZ.way_out(W, W.dev, 0)[0], "I-OUT: a way out is offered")


def sec_uexp(k):
    exp, off = FZ.u_exp(KIND, FZ.run_seed(KIND) ^ 0x1ee7)
    print("     projected for the next game hour: %s" % {c: round(v, 4) for c, v in (exp or {}).items()})
    check(not off, "U-EXP: a game hour of tick() against exposure() (10 %% or 0.01): %s" % (off or "honest"))


def sec_care(k, C):
    """I-CARE: every offered verb against its twin (no captive of the hive worse for it), the hive's decisions held."""
    seed = FZ.run_seed("i-care")
    H, hive = FZ.twin_world(seed)
    dev = HS.device(H, hive, KIND, deck=int((KS.SPECS[KIND].get("deck") or (1,))[0]), i=950)
    for s in range(dev["slots"] if C.holds else 0):
        w = HS.woman(H, "care%d" % s, seed=seed + s, age=30.0)
        FZ.hold_with_clock(H, hive, dev, w, s, in_world=False)
    levers = FZ.twin_levers(FZ.twin_ready(H), hive, [KIND])
    levers = [x for x in levers if x[1] == dev["id"]]
    bad = []
    for label, did, verb, place, tab, span in levers:
        worse, log, _turns = FZ.twin_check(H, hive, did, verb, place, tab, span, seed, hold_hive=True)
        if worse:
            bad.append((label, log[:1], worse[:2]))
    if not levers:
        return print("note  I-CARE: nothing is offered on it in the twins' hive: nothing judged")
    check(not bad, "I-CARE: %d offered verbs against their twins over their windows: %s" % (len(levers), bad[:3] or "nobody worse"))


# ------------------------------------------------------------------------------------------------------------ in the browser
def in_page(msgs, script):
    """The real devpanel.js + widgets.js in the client suite's tiny page (Node), with F = msgs (hdev_open messages) and
    the script after the page's own helpers (openP, live, frames, acts ...): the JSON of its last line, None without
    Node, the words of what went wrong."""
    node = shutil.which("node") or "/opt/node22/bin/node"
    if not os.path.exists(node):
        return None
    src = open(os.path.join(ROOT, "tests", "test_hollow_panel_client.py"), encoding="utf-8").read()
    page = src.split("RUN_JS = r'''", 1)[1].split("// ---------------------------------------------------------------------------------------------- 1. built once", 1)[0]
    tmp = tempfile.mkdtemp(prefix="hollow_kind_")
    try:
        for sub in [""] + sorted(d for d in os.listdir(os.path.join(ROOT, "web", "js")) if os.path.isdir(os.path.join(ROOT, "web", "js", d))):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            for name in os.listdir(os.path.join(ROOT, "web", "js", sub)):
                if name.endswith(".js"):
                    shutil.copyfile(os.path.join(ROOT, "web", "js", sub, name), os.path.join(tmp, "js", sub, name))
        for name, words in (("package.json", '{"type": "module"}'), ("fixtures.json", json.dumps(msgs)), ("run.mjs", page + script)):
            with open(os.path.join(tmp, name), "w", encoding="utf-8") as f:
                f.write(words)
        r = subprocess.run([node, "run.mjs", "file://" + tmp], capture_output=True, text=True, timeout=120, cwd=tmp)
        try:
            return json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            return r.stderr.strip()[-900:] or r.stdout[-900:] or "nothing said"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def sec_browser(k, C, S):
    """Every widget drawn, every enabled control pressed, and what it SENDS judged by the server's own argument check."""
    msgs, ents, refused = [], [], []
    for fill in (True, False):
        W = world(fill=fill, pack=PACK)
        conn = FZ.Conn("web")
        for tab in S.tabs:
            n0 = len(W.H.s.sent)
            W.H.devices.on_message(conn, {"t": "hdev_open", "pos": list(W.dev["a"]), "focus": 0, "tab": tab})
            msgs.append([x for c, x in W.H.s.sent[n0:] if x.get("t") == "hdev_open"][-1])
            ents.append(FZ.offers(W, conn))
            refused.append({v for v, lk in C.lock_by_verb.items() if lk.on == "slot" and C.holds and not W.dev["occ"][0]})
    res = in_page(msgs, PRESS_JS)
    if res is None:
        return print("skip  the browser half: no Node.js")
    if not isinstance(res, dict):
        return check(False, "the panel ran in Node: %s" % res)
    check(not res["warned"] and not res["missing"], "the browser draws every widget of every tab (%d; missing %s; warnings %s)" % (res["drawn"], res["missing"], res["warned"][:3]))
    sent, bad, known = collections.Counter(), [], set()
    for i, acts in enumerate(res["acts"]):
        for m in acts:
            ao = ents[i].get((m["a"], m["slot"]))
            sent[m["a"]] += 1
            if ao is None and m["a"] in refused[i]:
                known.add(m["a"])
            elif ao is None:
                bad.append((m["a"], m["slot"], "not offered"))
            elif m["ph"] != ("down" if ao.hold > 0 else "tap"):
                bad.append((m["a"], m["slot"], "sent as %s, the verb holds %.1f s" % (m["ph"], ao.hold)))
            elif not P.arg_check(ao, m.get("arg"))[0]:
                bad.append((m["a"], m["slot"], "sends %r: not an argument of %r" % (m.get("arg"), ao)))
    can = {v for e in ents for v, _ in e} - {x for x in (C.find or {}).get("acts", ())}
    check(not bad, "every control pressed sends an act the server accepts (%d acts of %d verbs) %s" % (sum(sent.values()), len(sent), bad[:4]))
    if known:
        print("     known: the key of a lock at an empty place sends, and the server refuses it: %s" % sorted(known))
    check(can <= set(sent), "every offered verb has a control that sends it (none for %s)" % sorted(can - set(sent)))
    return [m for acts in res["acts"] for m in acts]


PRESS_JS = r"""
// The half of gate.py that runs in Node, after the client suite's tiny page: every open message of F opened, every widget looked
// for, every enabled control pressed once as a person would; what the panel sent is printed as one JSON line.
const res = { drawn: 0, missing: [], acts: [], warned: [] };
for (const m of F) {
  const g = makeGame();
  const Pn = openP(g, m);
  frames(Pn, 5);
  const ids = [];
  const walk = (ws) => { for (const w of ws || []) { if (!w) continue; ids.push(w.w); if (w.kids) walk(w.kids); } };
  walk(m.head);
  for (const t of m.tabs) if (t.id === m.tab) walk(t.kids);
  for (const id of ids) { if (Pn.widgets[id] && Pn.widgets[id].el) res.drawn++; else res.missing.push(m.tab + '/' + id); }
  const seen = [];
  const settle = () => { answerAll(Pn, g, 'nothing', false); advance(0.3); frames(Pn, 2); };
  for (const id of ids) {
    const w = Pn.widgets[id];
    if (!w || !w.el) continue;
    const n0 = acts(g).length;
    const lock = w.el.classList.contains('hv-lock-order') || w.submit;
    if (lock && w.submit) {
      for (const b of w.el.querySelectorAll('button.hv-ltog')) b.click();           // (an order lock: every toggle pressed once)
      w.submit();
    } else if (w.dragTo) {
      const v = m.vals[id];
      if (v && v.en) { w.dragTo(v.range[0] === v.cur ? v.range[1] : v.range[0]); w.release(); }
    } else {
      const one = w.el.querySelector('.hv-chip');                                    // (a pair: the first of it chosen, then its keys)
      if (one && !one.disabled) one.click();
      for (const b of w.el.querySelectorAll('button[data-a]')) {
        if (b.disabled) continue;
        const k = acts(g).length;
        if (b.querySelector('.hv-hold')) { b.dispatch('pointerdown', { button: 0 }); if (acts(g).length > k) { key(Pn.el, 'Escape'); } }
        if (acts(g).length === k) b.click();
        if (acts(g).length === k) b.click();                                         // (an arm key: the second press)
        settle();
      }
    }
    settle();
    for (const a of acts(g).slice(n0)) if (a.ph !== 'cancel' && a.ph !== 'up') seen.push({ a: a.a, slot: a.slot, arg: a.arg, ph: a.ph, w: id });
  }
  res.acts.push(seen);
  closeAll();
}
res.warned = warned.slice(0, 8);
console.log(JSON.stringify(res));
"""


# ----------------------------------------------------------------------------------------------------------------- the run
def judge(key):
    """Every section for one kind; True when nothing of it failed."""
    global KIND
    KIND = key
    t0, n0, f0 = time.time(), len(FAILS), len(FZ.FAILS)
    errors.reset()
    mono0 = dict(P.MONOTONE)
    k = DV.KINDS[key]
    print("== %s (%s), seed %d" % (key, type(k).__module__, FZ.run_seed(key)), flush=True)
    C, S = sec_table(k)
    todo = [] if C is None else [
        ("verbs", sec_verbs, (k, C)), ("words", sec_words, (k, C, S)), ("size", sec_size, (k, C, S)), ("pure", sec_pure, (k, C, S)),
        ("offers", sec_offers, (k, C, S)), ("walks", sec_walks, (k,)), ("prefix", sec_prefix, (k, C)), ("uexp", sec_uexp, (k,)),
        ("care", sec_care, (k, C)), ("browser", sec_browser, (k, C, S))]
    for name, fn, args in todo:
        if A.only and name not in A.only.split(","):
            continue
        t = time.time()
        print("-- " + name, flush=True)
        try:
            fn(*args)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (name, type(e).__name__, e))
        print("     [%s %.1f s]" % (name, time.time() - t))
    mono = {x: v - mono0.get(x, 0) for x, v in P.MONOTONE.items() if x[0] == key and v != mono0.get(x, 0)}
    check(not mono, "the monitor undid nothing (panel.MONOTONE %s)" % mono)
    counts = errors.counts() if hasattr(errors, "counts") else {}
    check(not counts, "no error reported (%s)" % counts)
    n = len(FAILS) - n0 + len(FZ.FAILS) - f0
    print("== %s: %s in %.1f s" % (key, "all ok" if not n else "%d FAILED" % n, time.time() - t0), flush=True)
    return not n


def main():
    t0 = time.time()
    live = [k for k in KS.live_kinds() if k in DV.KINDS]
    want = [x for x in A.kind.split(",") if x]
    if "demo" in want:
        import test_hollow_panel_demo
        test_hollow_panel_demo.install()
    unknown = [x for x in want if x not in DV.KINDS]
    sleeping = [x for x in want if x in DV.KINDS and x not in live and x != "demo"]
    if unknown or (sleeping and not A.not_live):             # (never a run that judges nothing and says all is well)
        print("FAIL " + "; ".join(["%r is no device kind" % x for x in unknown] + [
            "%r is not live yet: add --not-live to judge it all the same" % x for x in sleeping if not A.not_live]))
        return 2
    if not want:
        want = [k for k in DV.KINDS if k not in live and P.compiled(k) is not None and not k.startswith("tk_")] if A.not_live else live
    bad = [k for k in want if not judge(k)]
    print("%s: %d kinds in %.1f s (%s)" % ("ALL OK" if not bad else "FAILED %s" % bad, len(want), time.time() - t0, ", ".join(want)))
    for f in (FAILS + FZ.FAILS)[:20]:
        print("  FAILED: " + f[:300])
    return 1 if bad or not want else 0


if __name__ == "__main__":
    sys.exit(main())
