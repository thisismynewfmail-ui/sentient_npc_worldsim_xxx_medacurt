"""One kind's panel, judged in half a minute (handbook 02_panel.md, section 3).

    cd <a worktree>;  $F/plan/bin/hrun <id> light 400 $F/runs/devkit/demo/panel/gate.py [--kind demo] [--walks 30] [--only table,verbs]

--kind demo (the default) is dev_demo.py beside this file; any other key is read from the worktree you stand in (`--tree` for another),
live or not - the two suites cannot do that yet (section 3).  It drives the suites' OWN functions (tests/test_hollow_panel.py,
tests/test_hollow_controls_fuzz.py, tests/hivetwin.py), never copies of them.  Writes nothing into the tree.
"""
import argparse, collections, copy, itertools, json, os, re, shutil, subprocess, sys, tempfile, time

HERE = os.path.dirname(os.path.abspath(__file__))
AP = argparse.ArgumentParser()
AP.add_argument("--kind", default="demo")
AP.add_argument("--tree", default=os.getcwd())
AP.add_argument("--walks", type=int, default=30)
AP.add_argument("--only", default="")
AP.add_argument("--dump", default="", help="write the open messages (one a tab) as JSON here")
A = AP.parse_args()
sys.argv = sys.argv[:1]                                     # (the suites read sys.argv at import)
sys.dont_write_bytecode = True
sys.path[:0] = [A.tree, os.path.join(A.tree, "tests"), HERE]

from sentient.hollow import devices as DV, kindspec as KS, panel as P, panel_math as PM, panel_text as T   # noqa: E402
REAL = DV.KINDS.get(A.kind)                                 # (the panel suite registers a stand-in under the real key `orrery`)
import hollowstand as HS                                    # noqa: E402
import test_hollow_controls_fuzz as FZ                      # noqa: E402
import test_hollow_panel as TP                              # noqa: E402  (registers its stand-in kinds; the walks need them)
from sentient.core import errors                            # noqa: E402
if REAL is not None:
    DV.KINDS[A.kind] = REAL                                 # the kind under test is the tree's own, never the suite's stand-in
from sentient.items import items as I                       # noqa: E402
from sentient.items.inventory import Inventory              # noqa: E402

GH = PM.GAME_HOUR
FAILS = []
KIND = A.kind


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what, flush=True)
    if not ok:
        FAILS.append(what)
    return ok


def load():
    DV.load_kinds()
    if KIND == "demo":
        import dev_demo
        HS.standin_kind("demo", cls=dev_demo.Demo, label="Slow Bench", name="Slow Bench", noun="the slow bench", slots=3, deck=(1,), pose="demo",
                        describe=dev_demo.Demo.describe, alien=dev_demo.Demo.alien,
                        makes={"salt": 1.0}, st={"on": 0, "w": 0.05, "cover": 0, "slipped": 0, "damp": 0})
        T.load_klines("demo_klines", ["demo"])
    return DV.KINDS[KIND]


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
    return W


PACK = ("hive_sigil", "iron_knife", "chitin_plate", "bread")


# ------------------------------------------------------------------------------------------------------------- the table
def sec_table(k):
    C = P.compiled(KIND)
    if not check(C is not None and not C.legacy, "%s has a panel table of its own (`controls = P.Controls(...)` in its class; class from %s)"
                 % (KIND, type(k).__module__)):
        sys.exit("nothing to judge yet: %s still runs on the framework's fallback panel" % KIND)
    S = P.struct(C, k.slots if C.holds else 0, None)
    types = collections.Counter(e.wd["type"] for e in S.index.values())
    types.update({"section": sum(1 for t in S.public["tabs"] for w in t["kids"] if w["type"] == "section")})
    print("     tabs %s, sig %s, %d widgets" % (list(S.tabs), S.sig, sum(types.values())))
    print("     widget types: %s" % dict(sorted(types.items())))
    miss = [t for t in P.TYPES if not types.get(t)]
    if KIND == "demo":
        check(not miss, "the demo uses every widget type the engine knows (%d; missing %s)" % (len(P.TYPES), miss))
    print("     verbs: %s" % {c: sorted(v for v, x in C.classes.items() if x == c) for c in sorted(set(C.classes.values()))})
    print("     effects: %s" % C.effects)
    return C, S


# --------------------------------------------------------------------------------------------- every verb, by the real door
ORDER = {"care": 0, "loot": 1, "sabotage": 2, "release": 3}


def answer(W, C, v, pl, ao):
    """The right answer for a lock's input verb (None: no lock, or its moment has not come)."""
    lk = C.lock_by_verb.get(v)
    pat = P.lock_answer(W.hive, W.dev, lk, c=P.Ctx(W.H, W.hive, W.dev, DV.KINDS[KIND], C, pl, W.H.devices))
    if lk.ltype == "pins":                                   # (at least two pins of every row changed, two left on, no two rows alike)
        pairs = list(itertools.combinations(range(len(pat[0])), 2))
        for pick in itertools.product(pairs, repeat=len(pat)):
            got = [[(not x) if j in two else x for j, x in enumerate(row)] for row, two in zip(pat, pick)]
            if PM.pins_ok(pat, got):
                return got
        return None
    if lk.ltype == "timing":
        for _ in range(60):
            if PM.timing_ok(P._real(W.H.devices, W.H), pat):
                break
            W.H.s.tick_n += 1
        return None
    return pat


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
    H, hive, dev, C = W.H, W.hive, W.dev, P.compiled(KIND)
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
                        arg = answer(W, C, v, pl, ao) if v in C.lock_by_verb else FZ.arg_for(W.rng, ao)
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


def sec_verbs(k, C):
    want = {v for v, c in C.classes.items() if c in P.VERB_CLASSES and v != "dial"} | {"dial." + p for p in C.dials}
    cls = lambda v: C.classes[v.split(".")[0]]
    done = {}
    for fill in (True, False, True):                         # a filled device; an empty one (the overload, the trap stops); a filled one
        left = want - {v for v, g in done.items() if g[0] == "ok"}
        if left:
            for v, g in drive(world(fill=fill, seed=11 + len(done), pack=PACK, warm=60.0), left).items():
                if v not in done or done[v][0] != "ok":
                    done[v] = g
    for v in sorted(want, key=lambda x: (cls(x), x)):
        g = done.get(v)
        if g is None:
            check(False, "%-8s %-9s never offered" % (cls(v), v))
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
    for v in ("start", "restart", "retune", "draw", "faster", "", None, 7) + tuple(C.cls.controls.hive_verbs):
        codes.append((FZ.go(W, conn, t="hdev_act", pos=list(W.dev["a"]), a=v, slot=0, rid=1) or {}).get("code"))
    check(set(codes) == {"refused"} and FZ.records(W) == before, "the hive's levers and junk verbs are refused and change nothing (%s)" % collections.Counter(codes))
    # a creative player: the effect without a sound
    W = world(pack=PACK)
    W.H.s.player.gamemode = "creative"
    a0 = W.hive["alarm"]
    got = drive(W, {v for v, c in C.classes.items() if c == "sabotage" and v not in ("ov_open", "ov_push")}, rounds=12)
    check(W.hive["alarm"] <= a0 and not W.dev.get("sab"), "a creative (unseen) player: %d sabotages answered %s, no alarm, no record"
          % (len(got), collections.Counter(g[0] for g in got.values())))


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
    ms, calls, vals0 = {}, [0], type(k).vals
    for tab in S.tabs:
        P.values(H, hive, dev, 0, tab, H.devices)
        best = 9e9
        for _ in range(5):                                   # (CPU time, the best of five averages: the machine is shared)
            t0 = time.process_time()
            for _ in range(40):
                P.values(H, hive, dev, 0, tab, H.devices)
            best = min(best, (time.process_time() - t0) / 40 * 1e3)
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
    check(max(x[0] for x in ms.values()) <= 0.3, "values: a pass <= 0.3 ms of CPU; {tab: (ms, how often vals() ran)} %s" % ms)
    FZ.view(W, conn, dev, 0, "machine" if "machine" in S.tabs else S.tabs[0])
    for tab in ("held", "machine"):
        if tab not in S.tabs:
            continue
        FZ.view(W, conn, dev, 0, tab)
        W.advance(5.0)
        lv = [x for c, x in H.s.sent if c is conn and x.get("t") == "hdev_live"]
        n = len(json.dumps(lv[-1], separators=(",", ":"))) if lv else 0
        check(n <= P.LIVE_MAX, "live: the message after 5 s, %s tab: %d bytes <= %d" % (tab, n, P.LIVE_MAX))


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
        print("     known, until kits (LESSONS.md 30): a lock per place answers \"shut\" at an EMPTY place while its verb is refused: %s" % sorted(empty, key=str))
    check(not dead, "no lock is drawn as usable while its verb is refused (a lock has no words for a `when`: let do_<verb> return the reason, "
          "02_panel.md 4.6) %s" % sorted(dead, key=str))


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
    levers = [x for x in levers if x[1] == dev["id"]] or levers
    bad = []
    for label, did, verb, place, tab, span in levers:
        worse, log = FZ.twin_check(H, hive, did, verb, place, tab, span, seed, hold_hive=True)
        if worse:
            bad.append((label, log[:1], worse[:2]))
    check(levers and not bad, "I-CARE: %d offered verbs against their twins over their windows: %s" % (len(levers), bad[:3] or "nobody worse"))


# ------------------------------------------------------------------------------------------------------------ in the browser
def sec_browser(k, C, S):
    """The real devpanel.js + widgets.js in the client suite's tiny page (Node): every widget drawn, every enabled control
    pressed, and what it SENDS judged by the server's own argument check."""
    node = shutil.which("node") or "/opt/node22/bin/node"
    if not os.path.exists(node):
        return print("skip  the browser half: no Node.js")
    src = open(os.path.join(A.tree, "tests", "test_hollow_panel_client.py"), encoding="utf-8").read()
    page = src.split("RUN_JS = r'''", 1)[1].split("// ---------------------------------------------------------------------------------------------- 1. built once", 1)[0]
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
    tmp = tempfile.mkdtemp(prefix="devkit_panel_")
    try:
        for sub in ("", "hollow"):
            os.makedirs(os.path.join(tmp, "js", sub), exist_ok=True)
            for name in os.listdir(os.path.join(A.tree, "web", "js", sub)):
                if name.endswith(".js"):
                    shutil.copyfile(os.path.join(A.tree, "web", "js", sub, name), os.path.join(tmp, "js", sub, name))
        open(os.path.join(tmp, "package.json"), "w").write('{"type": "module"}')
        json.dump(msgs, open(os.path.join(tmp, "fixtures.json"), "w"))
        open(os.path.join(tmp, "run.mjs"), "w", encoding="utf-8").write(page + open(os.path.join(HERE, "press.js"), encoding="utf-8").read())
        r = subprocess.run([node, "run.mjs", "file://" + tmp], capture_output=True, text=True, timeout=120, cwd=tmp)
        try:
            res = json.loads(r.stdout.strip().splitlines()[-1])
        except (ValueError, IndexError):
            return check(False, "the panel ran in Node: %s" % (r.stderr.strip()[-900:] or r.stdout[-900:]))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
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
        print("     known, until kits (LESSONS.md 30): the key of a lock at an empty place sends, and the server refuses it: %s" % sorted(known))
    check(can <= set(sent), "every offered verb has a control that sends it (none for %s)" % sorted(can - set(sent)))


def main():
    t0 = time.time()
    errors.reset()
    mono0 = dict(P.MONOTONE)
    k = load()
    print("panel gate: %s (%s) in %s, seed %d" % (KIND, type(k).__module__, A.tree, FZ.run_seed(KIND)))
    C, S = sec_table(k)
    todo = [("verbs", sec_verbs, (k, C)), ("words", sec_words, (k, C, S)), ("size", sec_size, (k, C, S)), ("offers", sec_offers, (k, C, S)),
            ("walks", sec_walks, (k,)), ("prefix", sec_prefix, (k, C)), ("uexp", sec_uexp, (k,)), ("care", sec_care, (k, C)), ("browser", sec_browser, (k, C, S))]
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
    mono = {key: v - mono0.get(key, 0) for key, v in P.MONOTONE.items() if key[0] == KIND and v != mono0.get(key, 0)}
    check(not mono, "the monitor undid nothing (panel.MONOTONE %s)" % mono)
    counts = errors.counts() if hasattr(errors, "counts") else {}
    check(not counts, "no error reported (%s)" % counts)
    fails = FAILS + FZ.FAILS
    print("%s in %.1f s" % ("ALL OK" if not fails else "%d FAILED" % len(fails), time.time() - t0))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
