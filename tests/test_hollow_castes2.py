"""The castes of a factory hive at their work (plan.md WP-23; economy_minds.md 6 and 11's C1-C8): the chore index, the one
hand that does a chore, the hive's own unseen hand, the decks' crews, legs and handoffs, calls, what a Keeper sees, floor
orders first, and what all of it costs.

    python3 -B tests/test_hollow_castes2.py [seed]          all of it: the stand-in sections, then a small world (~60 s)
    python3 -B tests/test_hollow_castes2.py --unit          the stand-in sections alone (seconds)
    python3 -B tests/test_hollow_castes2.py --only C2,C7    some of them (C1..C8, D1, U)
    python3 -B tests/test_hollow_castes2.py --kind KEY --unit
            one kind's chores on the stand-in hive - any kind registered: each opens when its rule comes true and closes
            when it is done, is refused to the player, a stranger and nobody, takes its materials all or not at all, and
            is done by the hive's own hand when nobody can see it.  One line a check, naming the kind and the job.

Worlds are made in a temporary folder; no language model; seeded.
"""
import os
import random
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True

import hollowstand as HS                                    # noqa: E402
from sentient.core import errors                            # noqa: E402
from sentient.hollow import chores as C                     # noqa: E402
from sentient.hollow import devices as D                    # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402
from sentient.hollow import kindspec as KS                  # noqa: E402

GH = KS.GAME_HOUR
FAILS = []
N = [0]
QUIET = [False]


def check(ok, what):
    N[0] += 1
    if not ok:
        FAILS.append(what)
    if not ok or not QUIET[0]:
        print(("ok   " if ok else "FAIL ") + what, flush=True)
    return bool(ok)


def section(name):
    print("\n== %s" % name, flush=True)


# ====================================================================== the stand-in hive
def unit(H, hive, uid, caste, deck=1):
    """One of the hive's own, out of the world (its index entry is all the chores read of it)."""
    H.s.npcs.index[uid] = {"id": uid, "name": uid, "alive": True, "ax": "unit", "hcaste": caste, "hdeck": deck,
                           "pos": [hive["x"] + 0.5, hive["y"] - 14.0 - 11.0 * (deck - 1), hive["z"] + 0.5]}
    if uid not in hive["units"]:
        hive["units"].append(uid)
    return uid


def stand(kinds=None, crew=("wright", "drone", "keeper", "sentinel", "mask")):
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=kinds)
    for i, c in enumerate(crew):
        unit(H, hive, "a%d" % (i + 1), c)
    hive["cantor"] = "a1"
    rich(hive)
    return H, hive


def rich(hive, n=40):
    """Everything in stock, no debt: what is short in a check is made short there."""
    st = hive["eco"]["stock"]
    for r in KS.STOCKS:
        if r in ECO.HIVE_COUNTERS or r in ("hoard",):
            continue
        st[r] = float(max(n, st.get(r, 0) or 0))
    hive["eco"]["debt"] = {}
    ECO._set_lumen(hive, 200.0)
    for ln in ("sap", "pneuma", "charge", "brine", "torque", "water"):
        hive["eco"]["line"][ln] = 1.0


def stocks(hive):
    out = {r: round(ECO.stock_of(hive, r), 4) for r in KS.STOCKS if r not in ("hoard", "money")}
    out.update({ln: hive["eco"]["line"].get(ln) for ln in ECO.EVENT_LINES})
    return out


def near(H, dev):
    """The player beside the device (on its deck): nothing here is done unseen."""
    a = dev["a"]
    H.s.player.pos = [a[0] + 4.5, a[1] + 0.0, a[2] + 0.5]


def far(H):
    H.s.player.pos = [4000.5, 61.0, 4000.5]


# ---------------------------------------------------------------------- a rule made true
def _val(op, v):
    if op in ("==", "is", ">=", "<="):
        return v
    if op == ">":
        return v + (1 if isinstance(v, int) else max(0.05, abs(v) * 0.1))
    if op == "<":
        return v - (1 if isinstance(v, int) and not isinstance(v, bool) else max(0.05, abs(v) * 0.2))
    if op == "in":
        return v[0]
    if op == "!=":
        return (not v) if isinstance(v, bool) else "x" if isinstance(v, str) else (v or 0) + 1
    return None


def make_true(rule, H, hive, dev, who):
    """Write the device's (or the hive's, or whoever is in it) state so that the rule holds; None when a clause is about
    something a test cannot set.  who(): a woman put into the device when a clause wants one."""
    if rule is None:
        return False
    if isinstance(rule, dict):
        return any(make_true(r, H, hive, dev, who) for r in rule["any"][:1])
    if len(rule) == 3 and isinstance(rule[0], str) and isinstance(rule[1], str):
        path, op, v = rule
        x = _val(op, v)
        seg = path.split(".")
        if seg[0] == "dev":
            if seg[1] == "occ":
                if x:
                    who()
                return True
            if seg[1] == "svc_h":
                dev["svc_t"] = H.now() - float(v) * GH - 1.0
                return True
            if seg[1] == "sab":
                if x:
                    dev["sab"] = {"grit": {"t": H.now(), "by": "p", "lv": 0.05, "eff": "stop", "lk": []}}
                else:
                    dev.pop("sab", None)
                return True
            if seg[1] == "mask":
                return True
            d = dev
            for s in seg[1:-1]:
                d = d.setdefault(s, {})
            d[seg[-1]] = x
            return True
        if seg[0] == "hive":
            if seg[1] == "stock":
                r = seg[2]
                if r == "lumen":
                    ECO._set_lumen(hive, float(x))
                elif r in ECO.HIVE_COUNTERS:
                    hive[r] = x
                else:
                    hive["eco"]["stock"][r] = float(x)
            elif seg[1] == "line":
                ln = hive["eco"]["line"]
                ln[seg[2]] = [x] * 3 if isinstance(ln.get(seg[2]), list) else x
            elif seg[1] == "walls":
                hive["eco"]["growth"].setdefault("walls", []).append({"cell": [1, 50, 1], "bid": 1, "meta": 0, "t": H.now()})
            elif seg[1] in ("band", "pw"):
                pass
            else:
                hive[seg[1]] = x
            return True
        if seg[0] == "med":
            n = who()
            n.d["med"][seg[1]] = x
            sm = H.s.npcs.index.get(n.id)
            if sm is not None:
                sm.setdefault("med", {})[seg[1]] = x
            r = H.s.npcs.records.get(n.id)
            if r is not None:
                r.setdefault("med", {})[seg[1]] = x
            return True
        return None
    for c in rule:
        if make_true(c, H, hive, dev, who) is None:
            return None
    return True


def kind_chores(key, seed=5, say=True):
    """One kind's chores on the stand-in hive (the --kind form; C2 and C3 run it for every live kind).  Returns how many
    chores were looked at."""
    k = D.KINDS.get(key)
    if not check(k is not None and key in KS.SPECS, "%s: the kind is registered (devices.KINDS and kindspec)" % key):
        return 0
    cs = C.specs(key, 2)
    if not check(bool(cs), "%s: has chores in a factory hive: %s" % (key, [c.job for c in cs])):
        return 0
    n = 0
    for c in cs:
        job, sp = c.job, c.spec
        tag = "%s/%s" % (key, job)
        H, hive = stand(kinds=())
        dev = HS.device(H, hive, key, deck=int((KS.field(key, "deck", 2) or (1,))[0] or 1))
        far(H)
        C.refresh(H, hive, dev, H.now())
        born = dev.get("ch") or []
        in_it = []

        def who():
            if in_it:
                return in_it[0]
            w = HS.woman(H, "w1", seed=seed, age=29.0)
            HS.hold_in(H, hive, dev, w, 0)
            in_it.append(w)
            return w
        if job in born:
            check(False, "%s: closed at a machine nothing is wrong with (open from the first: %s)" % (tag, born))
            continue
        ok = make_true(sp["when"], H, hive, dev, who) if sp.get("when") is not None else None
        if job == "collect" and sp.get("when") is None:
            tray = KS.field(key, "tray", 2) or {}
            if tray:
                dev["tray"] = {sorted(tray)[0]: 1.0}
                hive["eco"]["line"]["torque"] = 0.1
                ok = True
        if ok is None:
            check(False, "%s: its rule can be made true here: %r" % (tag, sp.get("when")))
            continue
        H.devices.touch(dev)
        C.on_touch(H, dev)
        caste = c.castes[0]
        openf = [(d["id"], s["job"]) for d, s in C.chores_open(H, hive, caste)]
        if not check((dev["id"], job) in openf, "%s: opens when its rule comes true (open for a %s: %s)" % (tag, caste, openf)):
            continue
        n += 1
        kw = {}
        if job == "skin":
            kw["mask"] = "a5"
        nd = {r: q for r, q in C.needs_of(sp, dev).items()}
        s0 = stocks(hive)
        no = [(b, C.do(H, hive, dev, job, b, **kw)) for b in ("p", None, "w9", "nobody")]
        check(not any(r for _b, r in no) and stocks(hive) == s0 and job in (dev.get("ch") or []),
              "%s: the player, nobody, a woman and a stranger are refused, and it stays open: %s" % (tag, no))
        if job in ("wall",):
            hive["eco"]["growth"]["walls"][:] = []
            H.place_blocks = lambda *a, **q: None
            hive["eco"]["growth"]["walls"].append({"cell": [1, 50, 1], "bid": 1, "meta": 0, "t": H.now()})
            from sentient.world import blocks as B
            hive["eco"]["growth"]["walls"][0]["bid"] = B.bid("hollow_vault")
        for res in nd:
            keep = {r: hive["eco"]["stock"].get(r) for r in nd}
            ln = {r: hive["eco"]["line"].get(r) for r in nd if r in ECO.EVENT_LINES}
            if res in ECO.EVENT_LINES:
                hive["eco"]["line"][res] = 0.0
            elif res == "core":
                hive["eco"]["stock"]["gems"] = hive["eco"]["stock"]["geodes"] = 0.0
            elif res == "lumen":
                ECO._set_lumen(hive, 0.0)
            else:
                hive["eco"]["stock"][res] = 0.0
            s1 = stocks(hive)
            r = C.do(H, hive, dev, job, "a1", **kw)
            check(not r and stocks(hive) == s1 and job in (dev.get("ch") or []),
                  "%s: without its %s nothing is done and nothing spent (%s; %s)" % (
                      tag, res, r, {q: v for q, v in stocks(hive).items() if v != s1[q]}))
            for q, v in keep.items():
                if v is not None:
                    hive["eco"]["stock"][q] = v
            hive["eco"]["line"].update(ln)
            had = hive["eco"]["stock"].get("crowns")
            rich(hive)
            hive["eco"]["stock"]["crowns"] = had            # (the crowns' own rule reads how many hang there)
        # unseen, on a copy: the hive's own hand once it has stood open unseen_h
        T = HS.clone(H)
        th = T.hives[hive["id"]]
        td = th["devices"][dev["id"]]
        s0 = stocks(hive)
        out = {}
        did = C.do(H, hive, dev, job, "a1", out=out, **kw)
        s1 = stocks(hive)
        spent = {r: round(s0[r] - s1[r], 4) for r in s0 if abs(s0[r] - s1[r]) > 1e-9 and r in nd}
        check(did is True, "%s: done by a %s of the hive (%r)" % (tag, caste, did))
        check(all(abs(spent.get(r, 0.0) - float(q)) < 1e-6 for r, q in nd.items() if r != "core"),
              "%s: its materials spent, all of them: %s of %s" % (tag, spent, nd))
        check(job not in (dev.get("ch") or []) and dev["id"] not in C.index(H).get(job, ()),
              "%s: closed when it is done (open: %s)" % (tag, dev.get("ch")))
        h = sp.get("unseen_h")
        if h is None:
            continue
        # growth's own jobs are done out of sight by its step (WP-16): here only that the index leaves them to it
        near(T, td)
        T.s.clock.t += float(h) * GH + 60.0
        C.refresh(T, th, td, T.now())
        C.beat(T, th, 20.0, T.now(), True)
        still = job in (td.get("ch") or [])
        if job in C.GROWTH_JOBS:
            far(T)
            C.beat(T, th, 20.0, T.now(), False)
            check(still and job in (td.get("ch") or []), "%s: in sight or out of it, left to growth's own hand" % tag)
            continue
        check(still, "%s: with the player beside it nobody does it unseen" % tag)
        far(T)
        C.beat(T, th, 20.0, T.now(), False)
        check(job not in (td.get("ch") or []), "%s: out of sight %.1f game hours, the hive's own hand has done it (open: %s)"
              % (tag, float(h), td.get("ch")))
    return n


def every_kind(seed):
    for key in [k for k in KS.BLOCK_ORDER if KS.SPECS[k]["live"] and 2 in KS.SPECS[k]["gen"]]:
        kind_chores(key)


# ====================================================================== the crowns: the nerve line, a scream
def crowned(H, hive, nid, deck, seed=3, will=0.1, task=None):
    """A crowned woman standing on a deck, in the stand-in world."""
    n = HS.woman(H, nid, seed=seed, age=30.0)
    now = H.now()
    n.pos = [hive["x"] + 0.5, hive["y"] - 14.0 - 11.0 * (deck - 1), hive["z"] + 0.5]
    n.d["taken"] = {"hive": hive["id"], "stage": "crown", "t": now - 600.0}
    n.d["crown"] = {"hive": hive["id"], "by": "a1", "t": now - 600.0, "grip": 0.85, "g0": 0.85, "pulse": 0.0, "n": 0,
                    "task": task or {"k": "idle"}, "will": will}
    H.s.npcs.active[nid] = n
    return n


def crowns(seed):
    """The crowns hear the hive's nerves (economy_minds.md 2.2: grip x (0.7 + 0.3 nerve) of the deck she stands on), and a
    crowned woman who hears a scream may slip hers, once (7.5: +0.3 on her next breakthrough)."""
    from sentient.hollow import ambient as AMB
    from sentient.hollow import captive_mind as CM
    from sentient.hollow import holds as HOLDS
    H, hive = stand(kinds=())
    hive["reach"], hive["power"] = 0.6, 1.0
    w1, w2 = crowned(H, hive, "w1", 1), crowned(H, hive, "w2", 2, seed=4)
    line = hive["eco"]["line"]

    def grips(nv):
        line["nerve"] = list(nv)
        return [HOLDS._crown_grip(H, w, w.d["crown"], hive) for w in (w1, w2)]
    full, cut, half = grips([1.0, 1.0, 1.0]), grips([1.0, 0.0, 1.0]), grips([1.0, 0.5, 1.0])
    check(abs(full[0] - 0.85) < 1e-6 and full[0] == full[1] == cut[0] == half[0] and abs(cut[1] - 0.85 * 0.7) < 2e-3
          and abs(half[1] - 0.85 * 0.85) < 2e-3,
          "a crown's grip hears the nerve line of its deck: deck 2's nerve 1 / 0.5 / 0 -> grip %s / %s / %s there, %s / %s / %s "
          "on deck 1" % (full[1], half[1], cut[1], full[0], half[0], cut[0]))
    line["nerve"] = [1.0, 0.0, 1.0]
    check(HOLDS._crown_grip(H, w2, w2.d["crown"], hive) == cut[1] and w2.d["crown"]["g0"] == 0.85,
          "... not worn down by it: her crown's own hold stays %s, the grip comes back with the nerve" % w2.d["crown"]["g0"])
    H1 = HS.stand_h()
    v1 = HS.v1_hive(H1)
    w = crowned(H1, v1, "w1", 1)
    v1["reach"], v1["power"] = 0.6, 1.0
    check(abs(HOLDS._crown_grip(H1, w, w.d["crown"], v1) - 0.85) < 1e-6, "a hive of generator 1 has no nerve line: its crowns as before")

    # a scream on deck 2: heard by the crowned women walking there, once each; three in ten of them slip
    line["nerve"] = [1.0, 1.0, 1.0]
    rng = random.Random(seed)
    state = random.getstate()
    random.seed(rng.random())
    n, slips, again, there = 400, 0, 0, 0
    now = H.now()
    AMB.event(hive, "scream_t", now, deck=2)
    for i in range(n):
        w = crowned(H, hive, "s%d" % i, 2, seed=5, will=0.0)
        HOLDS._crown_step(H, w, 0.05, 1.0, now + 1.0, True)
        a = bool(w.d["crown"].get("slip"))
        w.d["crown"].pop("slip", None)
        slips += a
        for k in range(2, 6):
            HOLDS._crown_step(H, w, 0.05, float(k), now + k, True)
        again += bool(w.d["crown"].get("slip"))
        H.s.npcs.active.pop(w.id, None)
    for i in range(100):
        w = crowned(H, hive, "o%d" % i, 1, seed=5, will=0.0)
        HOLDS._crown_step(H, w, 0.05, 1.0, now + 1.0, True)
        there += bool(w.d["crown"].get("slip"))
        H.s.npcs.active.pop(w.id, None)
    check(0.22 <= slips / n <= 0.38 and not again and not there,
          "a scream through deck 2's nerves: %d of %d crowned women there slip their crowns for a moment (0.3), once each (%d "
          "slipped again on the same scream), and none on deck 1 (%d of 100)" % (slips, n, again, there))
    # at the loom: her mind heard it (cm["scream_heard"]): her own hands stop
    hits = 0
    for i in range(200):
        loom = HS.device(H, hive, "loom", deck=2)
        w = HS.woman(H, "l%d" % i, seed=6, age=30.0)
        HS.hold_in(H, hive, loom, w, 0)
        w.pos = [hive["x"] + 0.5, hive["y"] - 25.0, hive["z"] + 0.5]
        w.d["crown"] = {"hive": hive["id"], "by": "a1", "t": now - 600.0, "grip": 0.85, "g0": 0.85, "pulse": 0.0, "n": 0,
                        "task": {"k": "device", "dev": loom["id"]}, "will": 0.1}
        CM._cm(w)["scream_heard"] = now
        HOLDS._crown_step(H, w, 0.05, 1.0, now + 1.0, True)
        fc = (H.devices._rt(w, now).get("force") or [None])[0]
        hits += fc == "resist"
        if "scream_heard" in CM._cm(w):
            hits = -999
        H.s.npcs.active.pop(w.id, None)
        del hive["devices"][loom["id"]]
    check(0.2 <= hits / 200.0 <= 0.4, "at the loom three in ten of those who heard it stop their own hands (%d of 200), and the "
                                     "scream is spent on her either way" % hits)
    told = C.table(H, hive, "slipped")
    check(len(told) >= 1, "... and the hive knows whose crown slipped: a Keeper comes to settle her (%d of them)" % len(told))
    random.setstate(state)


# ====================================================================== a Mask's words: what the hive knows of a town
def words(seed):
    """What the Lexicon Well learnt of a town's speech makes a stranger from there easier to believe (economy_minds.md 2.2:
    a lure's willingness + 0.1 x lexicon of her town) - there, nowhere else, and never in a hive of generator 1."""
    from types import SimpleNamespace as NS
    from sentient.hollow import alien_actions as AA
    H, hive = stand(kinds=())
    H.watch = None
    H1 = HS.stand_h()
    old = HS.v1_hive(H1)
    H1.watch = None
    her = HS.woman(H, "w1", seed=seed, age=30.0)
    her.d["tags"] = {}
    at = {"id": "t3"}
    ctx = NS(s=NS(clock=NS(hour=12.0), townreg=NS(town_at=lambda x, z: at)))

    def ask(h, hv_):
        mask = NS(id="m1", d={"hollow": {"hive": hv_["id"], "mask": {"integrity": 1.0}}})
        return AA.willingness(h, ctx, mask, her, "curious")
    st = hive["eco"]["study"]
    base = ask(H, hive)
    ECO.learn(hive, "lexicon", 0.5, sub="t3")
    half = ask(H, hive)
    ECO.learn(hive, "lexicon", 1.0, sub="t3")
    full = ask(H, hive)
    st["lexicon"] = {"t4": 1.0}
    other = ask(H, hive)
    check(0.0 < base < 0.85 and abs(half - base - 0.05) < 1e-6 and abs(full - base - 0.1) < 1e-6 and other == base,
          "a stranger who has her town's words is easier to believe: lexicon 0 / 0.5 / 1 of her town -> %.3f / %.3f / %.3f; "
          "another town's words are no help (%.3f)" % (base, half, full, other))
    check(ask(H1, old) == base, "a hive of generator 1 has no Lexicon: its Masks as before (%.3f)" % ask(H1, old))


# ====================================================================== the run
def errors_mine():
    return [e for e in sorted(errors._seen) if "Hollow" in str(e) or "hollow" in str(e)]


def main(argv):
    only = None
    kind = None
    unit_only = "--unit" in argv
    seed = 777
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--kind":
            kind = argv[i + 1]
            i += 1
        elif a == "--only":
            only = set(argv[i + 1].split(","))
            i += 1
        elif a.isdigit():
            seed = int(a)
        i += 1
    random.seed(seed)
    t0 = time.time()
    if kind:
        section("%s: its chores on the stand-in hive" % kind)
        kind_chores(kind)
    else:
        parts = [("U", "every live kind's chores (C2, C3)", every_kind), ("H", "the crowns: the nerve line, a scream", crowns),
                 ("W", "a Mask's words", words)]
        for key, name, fn in parts:
            if only is None or key in only:
                section("%s. %s" % (key, name))
                fn(seed)
    bad = errors_mine()
    check(not bad, "no errors: %s" % (bad[:3],))
    print("\n%d checks, %d failed, %.1f s" % (N[0], len(FAILS), time.time() - t0))
    if FAILS:
        for f in FAILS:
            print("FAIL " + f)
        sys.exit(1)
    print("ALL OK")


if __name__ == "__main__":
    main(sys.argv[1:])
