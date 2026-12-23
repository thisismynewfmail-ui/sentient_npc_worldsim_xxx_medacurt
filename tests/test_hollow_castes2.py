"""The castes of a factory hive at their work (plan.md WP-23; economy_minds.md 6 and 11's C1-C8): the chore index, the one
hand that does a chore, the hive's own unseen hand, the decks' crews, legs and handoffs, calls, what a Keeper sees, floor
orders first, and what all of it costs.

    python3 -B tests/test_hollow_castes2.py [seed]          all of it: the stand-in sections, then a small world (~60 s)
    python3 -B tests/test_hollow_castes2.py --unit          the stand-in sections alone (seconds)
    python3 -B tests/test_hollow_castes2.py --only U,C7     some of them (U the kinds' chores (C2, C3), J the hive's own,
                                                            C1, C4..C8, T and D1 the vital floor's orders, S a woman slung,
                                                            H the crowns, W a Mask's words, K the rest of what is theirs)
    python3 -B tests/test_hollow_castes2.py --kind KEY --unit
            one kind's chores on the stand-in hive - any kind registered: each opens when its rule comes true and closes
            when it is done, is refused to the player, a stranger and nobody, takes its materials all or not at all, and
            is done by the hive's own hand when nobody can see it.  One line a check, naming the kind and the job.

Worlds are made in a temporary folder; no language model; seeded.
"""
import contextlib
import copy
import math
import os
import random
import shutil
import sys
import tempfile
import time
import traceback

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


def own_jobs(seed):
    """The hive's own work, that no machine hosts (C.HIVE_JOBS): open while there is something to do, done by one of the
    hive's hands and by nobody else's, its materials spent then, and gone from the list."""
    from sentient.hollow import logistics as LG
    from sentient.world import blocks as B
    H, hive = stand(kinds=())
    H.place_blocks = lambda *a, **q: None
    frame = HS.device(H, hive, "frame", deck=1)
    HS.device(H, hive, "frame", deck=2)
    eco = hive["eco"]
    hall = {d: [int(hive["x"]) + 3, int(hive["y"]) - 14 - 11 * (d - 1), int(hive["z"])] for d in (1, 2, 3)}
    hive["a"]["vaults"] = [hall[1]]
    hive["a"]["gullets"] = [{"deck": d, "s": hall[d], "a": hall[d]} for d in hall]

    def open_(job, caste):
        return [j for j in C.hive_jobs(H, hive, caste, H.now()) if j["job"] == job]

    def one(job, caste, ready, dev=None, spent=(), after=None, **kw):
        was = open_(job, caste)
        ready()
        got = open_(job, caste)
        s0 = stocks(hive)
        no = [b for b in ("p", None, "w9", "nobody") if C.do(H, hive, dev, job, b, **kw)]
        same = stocks(hive) == s0 and len(open_(job, caste)) == len(got)
        out = {}
        did = C.do(H, hive, dev, job, "a1", out=out, **kw)
        s1 = stocks(hive)
        paid = {r: round(s0[r] - s1[r], 4) for r in dict(spent)}
        check(not was and len(got) >= 1 and not no and same, "%s: open once there is something to do (%d), the player, nobody, a "
              "woman and a stranger refused" % (job, len(got)))
        check(did is True and paid == dict(spent) and len(open_(job, caste)) < len(got),
              "%s: done by a %s's hand (%r), %s spent, gone from the list" % (job, caste, did, paid or "nothing"))
        if after is not None:
            after(out)
    # the hoard sorted: what is eaten to the larder, what is worth something left for the Masks - looked at, and that is work too
    food = eco["stock"].get("food")
    one("sort", "drone", lambda: hive.setdefault("vault_q", []).extend([{"k": "bread", "n": 3}]))
    check(eco["stock"].get("food") == food + 3, "sort: three loaves out of the hoard are in the larder (%s, %s)" % (food, eco["stock"].get("food")))
    one("sort", "drone", lambda: hive["vault_q"].append({"k": "diamond", "n": 1, "owner": "Ann"}))
    # a crate off a lower gullet while the tube has no breath
    eco["fb"]["walk"] = True
    plates = ECO.stock_of(hive, "plates")

    def home(out):
        g = (out.get("goods") or {}).get("n") or {}
        mid = ECO.stock_of(hive, "plates")
        C.store(H, hive, out.get("goods"), 1)
        check(g.get("plates") == 3.0 and mid == plates and ECO.stock_of(hive, "plates") == plates + 3,
              "goods: three plates in the hands that lifted them (%s), in the stores only when they are set down there" % g)
    one("goods", "drone", lambda: LG.gullet_put(hive, 2, {"n": {"plates": 3.0}, "q": []}), after=home, deck=2)
    eco["fb"].pop("walk")
    # a spark to a dark deck; and unseen, the hive's own hand an hour later
    pw = eco["power"]

    def dark():
        pw["failed"][1], pw["bank"][1], pw["band"][1], pw["fail_t"][1] = True, 0.0, "failed", H.now()
        eco["line"]["charge"] = 1.0
        eco["fb"]["blackstart"] = {"decks": [2]}
    one("spark", "wright", dark, spent={"charge": 1.0}.items(), deck=2)
    check(pw["failed"][1] is False and pw["bank"][1] >= 0.2, "spark: deck 2 has power again (bank %.2f)" % pw["bank"][1])
    dark()
    H.s.player.pos = [hall[2][0] + 0.5, float(hall[2][1]), hall[2][2] + 0.5]
    H.s.clock.t += GH + 30.0
    C.beat(H, hive, 20.0, H.now(), True)
    seen = pw["failed"][1]
    far(H)
    C.beat(H, hive, 20.0, H.now(), False)
    check(seen and pw["failed"][1] is False, "spark: with the player on that deck nobody lights it unseen; out of sight, an hour after "
          "it went dark, the hive's own hand has")
    # a design worked into a machine; a wall put back where it broke - the one at hand, not the oldest
    one("apply", "wright", lambda: eco["growth"].setdefault("up", []).append({"dev": frame["id"], "t": H.now()}), dev=frame,
        spent={"designs": 1.0, "plates": 1.0}.items())
    check(frame.get("up") == 1, "apply: the frame carries the design (up %s)" % frame.get("up"))
    cells = [[1, 50, 1], [9, 50, 9]]
    one("wall", "wright", lambda: eco["growth"].setdefault("walls", []).extend(
        {"cell": list(c), "bid": B.bid("hollow_vault"), "meta": 0, "t": H.now()} for c in cells), spent={"plates": 1.0}.items(),
        cell=cells[1])
    check([w["cell"] for w in eco["growth"]["walls"]] == [cells[0]], "wall: the hole he stood at is closed, the other still open (%s)"
          % [w["cell"] for w in eco["growth"]["walls"]])
    # each is offered to its caste, and to nobody else's
    dark()
    LG.gullet_put(hive, 3, {"n": {"plates": 1.0}, "q": []})
    eco["fb"]["walk"] = True
    of = {c: sorted({j["job"] for j in C.hive_jobs(H, hive, c, H.now())}) for c in ("wright", "drone", "keeper", "sentinel", "mask")}
    check(of == {"wright": ["spark", "wall"], "drone": ["goods"], "keeper": [], "sentinel": [], "mask": []},
          "each is its caste's: %s" % of)


def every_kind(seed):
    for key in [k for k in KS.BLOCK_ORDER if KS.SPECS[k]["live"] and 2 in KS.SPECS[k]["gen"]]:
        kind_chores(key)


# ====================================================================== the index, and the crews of the decks
def worker(H, hive, uid, caste, deck, tend=0.5):
    """One of the hive's own as chores.offer sees it in the world: (the unit, the context it thinks in)."""
    from types import SimpleNamespace as NS
    unit(H, hive, uid, caste, deck)
    at = list(H.s.npcs.index[uid]["pos"])
    n = NS(id=uid, pos=at, alive=True, hv_rt=None,
           d={"hollow": {"caste": caste, "hive": hive["id"], "deck": deck, "home": [int(v) for v in at], "drives": {"tend": tend}}})
    return n, NS(now=H.now, active={}, index=H.s.npcs.index)


def due(H, dev):
    """A machine nobody has had a hand on for days: its service is open."""
    dev["svc_t"] = H.now() - 30.0 * KS.GAME_DAY
    return dev


def index_(seed):
    """C1, the index's half: it follows a touch at once and a quiet change by its own turn, and what is done leaves it."""
    H, hive = stand(kinds=())
    wheels = [HS.device(H, hive, "dynamo", deck=1) for _ in range(12)]
    far(H)
    C.beat(H, hive, 20.0, H.now(), False)

    def open_():
        return {d["id"] for d, sp in C.chores_open(H, hive, "wright") if sp["job"] == "unjam"}
    was = open_()
    wheels[3].setdefault("st", {})["jam"] = True
    H.devices.touch(wheels[3])
    C.on_touch(H, wheels[3])
    check(not was and open_() == {wheels[3]["id"]}, "C1 a wheel jams and is touched: the index has it before anyone reads it (%s)"
          % sorted(open_()))
    wheels[7].setdefault("st", {})["jam"] = True             # (nobody says a word of it)
    near(H, wheels[7])
    hidden = wheels[7]["id"] not in open_()
    t, n = H.now(), 0
    while wheels[7]["id"] not in open_() and n < 200:
        n += 1
        t += 1.0
        H.s.clock.t = t
        C.beat(H, hive, 1.0, t, True)
    check(hidden and n * 1.0 <= C.LOOK_FULL + 1.0, "... one that jams without a word is found by the index's own round, the player "
          "beside it: after %d s of beats (a full round takes %.0f)" % (n, C.LOOK_FULL))
    did = C.do(H, hive, wheels[3], "unjam", "a1")
    check(did is True and wheels[3]["id"] not in open_() and wheels[3]["id"] not in C.index(H).get("unjam", ()),
          "... and what is done is gone from it at once (%s)" % sorted(open_()))


def crews(seed):
    """C7: a crew to every deck of a factory hive, each with a home there; what its own deck needs comes first."""
    import collections
    H, hive = stand(crew=())
    # (the stand-in's plan lists no niches in hive["a"] as the generator's does: they are its rest devices)
    niches = [[], [], [], []]
    for d in H.devices.devices_of(hive, "rest"):
        niches[C.deck_of(hive, d)].append([int(v) for v in d.get("stand") or d["a"]])
    hive["a"]["rest_by_deck"] = niches
    rest = [len(p) for p in niches]
    check(all(rest), "a niche or more on every deck of the stand-in hive (%s)" % rest)
    for size, total in (("small", 24), ("medium", 35), ("large", 46)):
        hive["size"] = size
        crew = C.crews_v2(H, hive)
        by = collections.Counter(c["caste"] for c in crew)
        decks = {k: collections.Counter(c["deck"] for c in crew if c["caste"] == k) for k in by}
        check(len(crew) == total and all(decks[k][d] >= 1 for k in ("keeper", "wright", "drone") for d in (1, 2, 3))
              and all(set(decks[k]) == {0} for k in C.SURFACE) and decks["sentinel"][0] >= 1 and len(decks["sentinel"]) >= 3,
              "C7 %s: %d people, Keepers, Wrights and a Drone on every deck (Keepers %s, Wrights %s, Drones %s, Sentinels %s)"
              % (size, len(crew), dict(decks["keeper"]), dict(decks["wright"]), dict(decks["drone"]), dict(decks["sentinel"])))
        off = [(c["caste"], c["deck"], C.deck_at(hive, c["home"])) for c in crew if C.deck_at(hive, c["home"]) != c["deck"]]
        check(not off, "... everyone's home is on the deck it works (%s)" % off[:4])
        lone = []
        for d in (1, 2, 3):
            homes = [tuple(c["home"]) for c in crew if c["deck"] == d and c["caste"] != "sentinel"]
            if len(set(homes)) < min(len(homes), rest[d] if d < len(rest) else 0):
                lone.append((d, len(homes), len(set(homes)), rest[d]))
        check(not lone, "... a niche to each while there are any (%s of %s niches a deck)" % (lone or "all apart", rest))
        held = [tuple(c["home"]) for c in crew if c["caste"] == "sentinel"]
        check(len(set(held)) == len(held), "... and every Sentinel a place of its own (%d of them, %d places)" % (len(held), len(set(held))))
        check(crew == C.crews_v2(H, hive), "... the same crew again for the same hive")
    # with posts in the plan: a post to a Sentinel first, then the deck's halls
    hive["a"]["posts"] = [{"k": "sentinel", "p": list(niches[1][3]), "deck": 1}]
    hive["a"]["spawn_by_deck"] = [[], [list(niches[1][5]), list(niches[1][6])], [], []]
    ones = [c["home"] for c in C.crews_v2(H, hive) if c["caste"] == "sentinel" and c["deck"] == 1]
    check(ones == [niches[1][3], niches[1][5], niches[1][6]], "... a deck's post first, then places in its halls (%s)" % ones)
    hive["a"].pop("posts"), hive["a"].pop("spawn_by_deck")
    # who works which deck
    hive["size"] = "small"
    w = {d: worker(H, hive, "w%d" % d, "wright", d) for d in (1, 2, 3)}
    for dev in list(hive["devices"].values()):
        dev["svc_t"] = H.now()
    one = due(H, HS.device(H, hive, "frame", deck=1))
    two = due(H, HS.device(H, hive, "frame", deck=2))
    C.look(H, hive, H.now())

    def jobs(d, top=0):
        n, ctx = w[d]
        return [(o["dev"], o["job"]) for o in C.offer(H, ctx, n, "wright", top=top)]
    got = {d: [x for x, j in jobs(d) if j == "service"] for d in w}
    check(got == {1: [one["id"]], 2: [two["id"]], 3: []},
          "C7 a service due on decks 1 and 2: each deck's Wright is offered its own and no other's (%s)" % got)
    jam = HS.device(H, hive, "dynamo", deck=1)
    jam.setdefault("st", {})["jam"] = True
    H.devices.touch(jam)
    C.on_touch(H, jam)
    sc = {d: [round(o["score"], 3) for o in C.offer(H, w[d][1], w[d][0], "wright", top=0) if o["job"] == "unjam"] for d in w}
    check(all(sc[d] for d in w) and sc[1][0] > max(sc[2][0], sc[3][0]),
          "... a wheel at a standstill calls them all, its own deck's Wright first (%s)" % sc)
    hive["units"].remove("w3")
    H.s.npcs.index["w3"]["alive"] = False
    alone = {d: sorted(C.decks_of(H, hive, w[d][0], "wright")) for d in (1, 2)}
    check(3 in alone[2] and 3 not in alone[1], "... deck 3's Wright gone: the one on deck 2 works it too (%s)" % alone)


# ====================================================================== who goes for whom
def going(seed):
    """The rules of who goes for whom, by themselves: the vital floor's asks (audit D1(b)), and the Throatway - who rides,
    whom a Keeper of the far deck is promised to, and for how long (audit F3)."""
    from types import SimpleNamespace as NS
    from sentient.hollow import alien_actions as AA
    H, hive = stand(kinds=(), crew=("wright",))
    act, brains = H.s.npcs.active, H.s.npcs.brains

    def at(deck, dx=0.0):
        return [hive["x"] + 0.5 + dx, hive["y"] - 14.0 - 11.0 * (deck - 1), hive["z"] + 0.5]

    def body(uid, pos, **d):
        n = NS(id=uid, pos=list(pos), alive=True, hv_rt=None, body=NS(unconscious=False, health=lambda: 1.0), d=d)
        act[uid], brains[uid] = n, NS(interrupt=None, current=None)
        return n

    def keeper(uid, deck, dx=0.0, lead=None):
        unit(H, hive, uid, "keeper", deck)
        H.s.npcs.index[uid]["pos"] = at(deck, dx)
        h = {"caste": "keeper", "hive": hive["id"], "deck": deck, "home": [int(v) for v in at(deck)], "drives": {}}
        if lead:
            h["lead"] = {"id": lead, "to": "pen", "t": H.now()}
        return body(uid, at(deck, dx), hollow=h)

    def ask(nid, prio, why, to="h1:cradle:0", **kw):
        o = dict({"id": nid, "to": to, "why": why, "t": H.now(), "prio": prio, "fb": [], "after": None}, **kw)
        hive["orders"] = [x for x in hive.get("orders") or [] if x["id"] != nid] + [o]
        return o
    near1, near3 = keeper("k1", 1, 6.0), keeper("k3", 3, 2.0)
    led = keeper("k2", 1, 1.0, lead="w9")
    her = body("w1", at(1))
    # the vital floor: the nearest who leads nobody, his mind told at once
    ask("w1", 1, "need")
    none = dict(C.floor_watch(H, hive, H.now()))
    o = ask("w1", 3, "failing:water")
    got = dict(C.floor_watch(H, hive, H.now()))
    check(not none and list(got) == ["k1"] and got["k1"][0] == "w1" and brains["k1"].interrupt == "floor" and C.floor_of(H, hive, "k1") == "w1"
          and brains["k3"].interrupt is None,
          "D1 a failing body is told to the nearest Keeper who leads nobody, at once; a move of prio 1 to none (%s, %s)" % (none, got))
    act.pop("k1")
    H.s.clock.t += 1.0
    far_ = dict(C.floor_watch(H, hive, H.now()))
    check(list(far_) == ["k3"], "D1 nobody free on her deck: the one of deck 3 is sent, across the decks (%s)" % far_)
    act.pop("k3")
    H.s.clock.t = o["t"] + 2.0
    soon = dict(C.floor_watch(H, hive, H.now()))
    H.s.clock.t = o["t"] + C.FLOOR_LATE + 0.1
    late = dict(C.floor_watch(H, hive, H.now()))
    check(not soon and list(late) == ["k2"], "D1 everybody leads someone: after %.0f s one of them is to let go of his errand (%s, then %s)"
          % (C.FLOOR_LATE, soon, late))
    # one who is told and does not come to it is passed over; one who took it is left to it
    act["k3"] = near3
    H.s.clock.t += C.FLOOR_TRY + 1.0
    after = dict(C.floor_watch(H, hive, H.now()))
    check(list(after) == ["k3"], "D1 one who has not come to it in %.0f s is passed over (%s)" % (C.FLOOR_TRY, after))
    o["by"], o["bt"] = "k3", H.now()
    H.s.clock.t += C.FLOOR_TRY + 1.0
    C.floor_watch(H, hive, H.now())
    took = dict(C.floor_watch(H, hive, H.now()))
    H.s.clock.t = o["bt"] + C.HOLD_R + 1.0
    lost = dict(C.floor_watch(H, hive, H.now()))
    check("k3" not in took and len(took) == 0 and len(lost) == 1, "D1 while one is on his way with it nobody else is sent; %.0f s without "
          "a word from him and somebody is (%s, %s)" % (C.HOLD_R, took, lost))
    # one who leads another whose body is failing too lets nobody go
    ask("w9", 3, "failing:heat")
    for u in ("k1", "k3"):
        act.pop(u, None)
    o.pop("by"), o.pop("bt")
    C.table(H, hive, "floor").clear()
    C._rt(H)["no"].clear()
    body("w9", at(1, 1.5))
    H.s.clock.t += 30.0
    both = {v[0] for v in C.floor_watch(H, hive, H.now()).values()}
    check("w1" not in both, "D1 a Keeper who leads a failing body is not called away from it (%s)" % both)
    act["k1"], act["k3"], hive["orders"] = near1, near3, []
    act.pop("w9")

    # the Throatway: who rides
    HS.standin_kind("tt_tube", cls=tube_kind(), **TUBE)
    KS.SPECS["tt_tube"]["live"] = True
    try:
        a, b = HS.device(H, hive, "tt_tube", deck=1), HS.device(H, hive, "tt_tube", deck=3)
        C.forget(H, hive)
        me = NS(v2=True, on_foot=False, to="h1:cradle:0", hive=hive, H=H, tube=None, far_go=lambda *q, **k: True)

        def rides(frm=1, to=3, **kw):
            me.tube = None
            me.__dict__.update({"to": "h1:cradle:0", "on_foot": False}, **kw)
            near1.pos = at(frm)
            r = AA.HollowLead._by_tube(me, near1, NS(now=H.now), her, at(to))
            return bool(r and [d["id"] for d in me.tube] == [a["id"], b["id"]])
        o = ask("w1", 1, "need")
        plain = rides()
        walks = {"to a deck without a station": rides(to=2), "on her own deck": rides(to=1), "a second ride": rides(on_foot=True)}
        for k, name in (("maw", "the way in"), ("home", "the way out"), ("stand:1,2,3", "a stand of the gallery")):
            walks[name] = bool(AA.HollowLead._by_tube(NS(**dict(me.__dict__, to=k, on_foot=False)), near1, NS(now=H.now), her, at(3)))
        check(plain and not any(walks.values()), "C4 to another deck with a station on both she rides; on foot: %s" % sorted(walks))
        hive["eco"]["fb"]["walk"] = True
        breath = rides()
        hive["eco"]["fb"].pop("walk")
        b["st"]["jam"] = True
        C.on_touch(H, b)
        jam = rides()
        b["st"].pop("jam")
        b["occ"][0] = "w7"
        full = rides()
        b["occ"][0] = None
        check(not breath and not jam and not full and rides(), "C4 no breath in the tube, a station jammed, or no place in it: by the stairs")
        o = ask("w1", 3, "failing:water", t0=H.now())
        young = rides()
        H.s.clock.t += AA.TUBE_FLOOR_S + 0.5
        old = rides()
        check(not young and old, "D1 the vital floor's order goes on foot at once, and by the tube once it is %.0f s old (%s, %s)"
              % (AA.TUBE_FLOOR_S, young, old))
        # and who is promised to her over there
        o = ask("w1", 1, "need")
        nobody = C.reserve_keeper(H, hive, "w1", 2, H.now(), not_by="k1")
        who = C.reserve_keeper(H, hive, "w1", 3, H.now(), not_by="k1")
        check(nobody is None and who == "k3" and o["far"]["by"] == "k3" and C.launch_ok(H, hive, "w1"),
              "F3 a Keeper of the far deck is promised to her (%s; for a deck with none: %s), and the capsule may go" % (who, nobody))
        near3.d["hollow"]["lead"] = {"id": "w5", "to": "pen", "t": H.now()}
        busy = (C.launch_ok(H, hive, "w1"), C.reserve_keeper(H, hive, "w1", 3, H.now(), not_by="k1"))
        near3.d["hollow"]["lead"] = {"id": "w1", "to": "pen", "t": H.now()}
        hers_ = C.launch_ok(H, hive, "w1")
        near3.d["hollow"].pop("lead")
        check(busy == (False, None) and hers_, "F3 not one who leads somebody else (%s); one who leads her is still hers" % (busy,))
        t = H.now()
        o["far"]["t"] = t
        check(C.launch_ok(H, hive, "w1", t + C.HOLD_R - 1.0) and not C.launch_ok(H, hive, "w1", t + C.HOLD_R + 1.0),
              "F3 a promise not renewed is none after %.0f s: no capsule goes on it" % C.HOLD_R)
        near3.body.unconscious = True
        check(not C.launch_ok(H, hive, "w1", t), "F3 ... nor one of a Keeper who lies senseless")
        near3.body.unconscious = False
        # a ride that does not end
        o.update(via=b["id"], ride=t, legs=[{"kind": "capsule", "from": a["id"], "to": b["id"]}])
        her.d["ahold"] = {"dev": a["id"], "slot": 0}
        still = (AA.riding(o, her, t + 40.0), AA.riding(o, her, t + GH + 1.0))
        her.d["ahold"] = {"dev": b["id"], "slot": 0}
        flown = (AA.riding(o, her, t + GH + 1.0), AA.riding(o, her, t + AA.RIDE_S + 1.0))
        check(still == (True, False) and flown == (True, False), "F3 a capsule that has not left within a game hour is no ride any more "
              "%s; one that has, for %.0f s %s" % (still, AA.RIDE_S, flown))
    finally:
        HS.forget_kind("tt_tube")
        C._SPECS.pop(("tt_tube", 2), None)


# ====================================================================== a woman slung behind whoever carries her
class Ground:
    """A stand-in world of whole blocks: solid(x, y, z) says where there is one."""
    def __init__(self, solid):
        from sentient.world import blocks as B
        self.solid, self.stone = solid, B.bid("stone")

    def get(self, x, y, z):
        return self.stone if self.solid(x, y, z) else 0

    def get_meta(self, x, y, z):
        return 0

    def get_tile(self, x, y, z):
        return None


def slung(seed):
    """holds._place_sling: limp, she floats a metre behind him and a metre above his feet, up and down the stairs and round
    corners - never in the ground or a wall, never sunk below his knees, never thrown a metre up in one step."""
    from types import SimpleNamespace as NS
    from sentient.hollow import holds as HOLDS

    def walk(solid, pts, yaw_of=None, seed_=1):
        """The holder along the points at 1.7 m/s, his feet on the ground; [(up, behind, clear, how far she moved)]."""
        w = Ground(solid)
        H = NS(s=NS(world=w))
        her = NS(id="n%d" % seed_, pos=[pts[0][0], pts[0][1] + 1.1, pts[0][2]], vel=[0.0] * 3, yaw=0.0, crouch=False, pose=None,
                 anim="idle", on_ground=True, fall_start=None, sitting=None, sleeping=False)
        him = NS(id="a1", pos=list(pts[0]), yaw=0.0)
        rt, out, t, last = {"trail": [], "sg": None}, [], 0.0, None
        for a, b in zip(pts, pts[1:]):
            d = math.dist(a, b)
            n = max(1, int(round(d / 0.085)))
            for i in range(n):
                p = [a[k] + (b[k] - a[k]) * (i + 1) / n for k in range(3)]
                if abs(b[0] - a[0]) + abs(b[2] - a[2]) > 1e-6:
                    him.yaw = math.atan2(-(b[0] - a[0]), -(b[2] - a[2]))
                him.pos = p
                tr = rt["trail"]
                if not tr or math.dist(tr[-1], p) > 0.35:
                    tr.append(tuple(p))
                t += 0.05
                HOLDS._place_sling(H, her, him, rt, t)
                out.append((her.pos[1] - p[1], math.hypot(her.pos[0] - p[0], her.pos[2] - p[2]), HOLDS._float_free(w, her.pos),
                            math.dist(last, her.pos) if last else 0.0))
                last = list(her.pos)
        return out[20:]

    def say(name, got, lo, hi, step):
        up, back = [g[0] for g in got], [g[1] for g in got]
        jump = max(g[3] for g in got)
        check(min(up) >= lo and max(up) <= hi and min(back) > 0.3 and max(back) < 1.6 and all(g[2] for g in got) and jump <= step,
              "slung %s: %.2f-%.2f m above his feet, %.2f-%.2f m from him, in the open all the way, at most %.2f m in one step"
              % (name, min(up), max(up), min(back), max(back), jump))
    # (the stairs: a block a metre, his feet on the tread's front edge: up in the last fifth of it)
    flat = [(0.5 + i, 10.0, 0.5) for i in range(14)]
    say("on the level", walk(lambda x, y, z: y < 10, flat), 1.05, 1.15, 0.2)

    def tread(x):
        return 10 + max(0, min(8, x - 3))
    up = []
    for x in range(0, 16):
        up += [(x + 0.1, float(tread(x)), 0.5), (x + 0.8, float(tread(x)), 0.5)]
    say("up a flight of stairs", walk(lambda x, y, z: y < tread(x), up), 1.05, 1.2, 0.9)
    say("down it again", walk(lambda x, y, z: y < tread(x), up[::-1]), 1.05, 1.75, 1.1)
    # a winding stair, a wall on either hand: what is behind him at a turn is the wall, his own steps lie a block lower
    ring = [(0, 0), (1, 0), (2, 0), (2, 1), (2, 2), (1, 2), (0, 2), (0, 1)]

    def well(x, y, z):
        return (x, z) not in ring or y < 10 + ring.index((x, z))
    wind = [(x + 0.5, 10.0 + k, z + 0.5) for k, (x, z) in enumerate(ring)]
    steps = [wind[0]]
    for a, b in zip(wind, wind[1:]):                # (up at the edge between two of them, as a body steps)
        m = [(a[0] + b[0]) / 2, (a[2] + b[2]) / 2]
        steps += [(m[0], a[1], m[1]), (m[0], b[1], m[1]), b]
    say("up a winding stair", walk(well, steps), 1.0, 1.2, 1.2)
    say("down it", walk(well, steps[::-1]), 1.05, 1.95, 1.2)
    # a corridor one wide and three high, round two corners, and back the way he came
    way = [(x, 5) for x in range(0, 8)] + [(7, z) for z in range(6, 12)] + [(x, 11) for x in range(8, 14)]
    halls = set(way)
    pts = [(x + 0.5, 10.0, z + 0.5) for x, z in way]
    say("round the corners of a corridor and about", walk(lambda x, y, z: y < 10 or y > 12 or (x, z) not in halls, pts + pts[::-1][1:]),
        1.05, 1.15, 1.6)
    # the same stairs under a low slope of a roof (two and a half blocks above each tread)
    say("up under a low roof", walk(lambda x, y, z: y < tread(x) or y > tread(x) + 2, up), 0.8, 1.2, 1.2)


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


# ====================================================================== the small world (C1, C4-C6, C8, D1)
class FakeWS:
    def __init__(self):
        self.sent = []

    def send_json(self, m):
        self.sent.append(m)

    def send_text(self, t):
        if len(self.sent) > 4000:
            del self.sent[:2000]


class X:
    """A session with one factory hive in it."""

    def __init__(self, s, H, h, ws):
        self.s, self.H, self.h, self.ws, self.mgr = s, H, h, ws, s.npcs


def ticks(x, n, fn=None, every=5):
    """n ticks of the world - or until fn(i), asked every few, says so: then the tick it did (else None)."""
    for i in range(n):
        x.s._tick(0.05)
        if fn is not None and i % every == 0 and fn(i):
            return i
    return None


def load_round(s, x, z, r):
    w = s.world
    cx, cz = int(x) >> 4, int(z) >> 4
    cs = [(cx + i, cz + j) for i in range(-r, r + 1) for j in range(-r, r + 1)]
    for c in cs:
        w.request(*c)
    for c in cs:
        w.wait_chunk(c[0], c[1], 60)


def put(x, n, pos):
    br = x.mgr.brains.get(n.id)
    if br is not None and br.current is not None:
        br.finish(x.mgr, interrupted=True)
    n.pos = [float(v) for v in pos]
    n.vel = [0.0, 0.0, 0.0]
    n.fall_start = None


def mid(c):
    return [c[0] + 0.5, c[1] + 0.01, c[2] + 0.5]


def settle(x, seed):
    """The crew a factory hive is founded with (chores.crews_v2), living where it says - what manager._people does with it
    (WP-30): who is there of a caste already moves to the home given, the others are made."""
    from sentient.hollow import units as U
    H, h, mgr = x.H, x.h, x.mgr
    rng = random.Random(seed)
    left = {}
    for u in h["units"]:
        left.setdefault((mgr.index.get(u) or {}).get("hcaste"), []).append(u)
    town = min(x.s.towns, key=lambda t: (t["x"] - h["x"]) ** 2 + (t["z"] - h["z"]) ** 2, default={})
    crew = C.crews_v2(H, h)
    for c in crew:
        at, here = mid(c["home"]), left.get(c["caste"]) or []
        if here:
            uid = here.pop(0)
        else:
            uid = mgr.new_id()
            d = U.make_alien(rng, uid, h, c["caste"], town.get("culture") or "hearth", getattr(x.s, "hist", None), x.s.seed)
            d["pos"], d["state"] = list(at), "background"
            d["hollow"]["home"] = list(c["home"])
            mgr._register(d)
            mgr.index[uid].update({"ax": "unit", "pos": list(at), "pos_valid": True, "hcaste": c["caste"],
                                   "loc": {"kind": "street", "key": None}})
            mgr._write(d)
            h["units"].append(uid)
            mgr._note_loose(uid, at)
        sm, n = mgr.index[uid], mgr.active.get(uid)
        sm["hdeck"], sm["hhome"] = c["deck"], list(c["home"])
        rec = n.d if n is not None else mgr.load_record(uid)
        rec["hollow"]["home"], rec["hollow"]["deck"] = list(c["home"]), c["deck"]
        if n is not None:
            put(x, n, at)
        else:
            rec["pos"] = list(at)
            mgr._write(rec)
            sm["pos"], sm["pos_valid"] = list(at), True
            H.activate(uid, at)
    C.forget(H, h)
    return crew


@contextlib.contextmanager
def alone(x):
    """The Cantor's decisions and the gallery's orders held off: a section's own orders are the only ones there are."""
    from sentient.hollow import cantor as CT
    from sentient.hollow import gallery as GAL
    keep = (CT.decide, CT.decide_v2, GAL.stock)
    CT.decide = CT.decide_v2 = GAL.stock = lambda *a, **k: None

    def led():
        """Whom a Keeper has on his cord, or has set out for."""
        got = set()
        for u in keepers(x):
            got.add((x.mgr.active[u].d["hollow"].get("lead") or {}).get("id"))
            cur = act(x, u)
            if cur is not None and cur.name in ("hollow_order", "hollow_lead", "hollow_subdue"):
                got.add(cur.kw.get("target"))
        return got - {None}

    def settled(i):
        """(who is on a cord already comes to where she was going first: she would sit down in the section's own machine)"""
        going = led()
        x.h["orders"] = [o for o in x.h.get("orders") or [] if o.get("id") in going]
        return not going
    ticks(x, 6000, settled)
    was, x.h["orders"] = x.h.get("orders") or [], []
    try:
        yield
    finally:
        CT.decide, CT.decide_v2, GAL.stock = keep
        x.h["orders"] = [o for o in was if (o.get("id") in x.mgr.active)]


@contextlib.contextmanager
def standins(x, *rows):
    """Stand-in kinds made live for a section, the Cantor's plan with them: (key, class, row).  Afterwards everything is as
    it was."""
    from sentient.hollow import alloc as AL
    keys = []
    try:
        for key, cls, row in rows:
            HS.standin_kind(key, cls=cls, **row)
            KS.SPECS[key]["live"] = True
            keys.append(key)
        C.forget(x.H, x.h)
        known = AL._registry_rows()
        known.update({key: {f: KS.field(key, f, 2) for f in AL._ROW_FIELDS if f in KS.SPECS[key]} for key in keys})
        AL.plan_of(None)
        AL._PLANS[None] = (AL._PLANS[None][0], AL._Plan(known))
        yield
    finally:
        AL._PLANS.pop(None, None)
        for key in keys:
            HS.forget_kind(key)
            C._SPECS.pop((key, 2), None)
        C.forget(x.H, x.h)


@contextlib.contextmanager
def turned(x, *devs):
    """Machines of the hive turned into others for a section: (device, kind, slots, st) - the block at the anchor as well (the
    framework lets go of whoever sits in a machine whose block is another's).  They are themselves again after."""
    from sentient.world import blocks as B
    w = x.s.world
    was = [(d, copy.deepcopy(d)) for d, _k, _n, _s in devs]
    laid = [(d["a"], w.get(*d["a"]), w.get_meta(*d["a"])) for d, _k, _n, _s in devs]
    lent = [k for k in {kind for _d, kind, _n, _s in devs} if B.HOLLOW_DEVICE.get(k) is None]
    try:
        for k in lent:
            B.HOLLOW_DEVICE[k] = B.HOLLOW_DEVICE["berth"]
        for (d, kind, slots, st), (a, _bid, meta) in zip(devs, laid):
            d.update({"kind": kind, "slots": slots, "occ": [None] * slots, "st": dict(st), "on": True, "broken": False,
                      "tray": {}, "ch": [], "ch_t": {}})
            w.set(a[0], a[1], a[2], B.HOLLOW_DEVICE[kind], meta)
        C.forget(x.H, x.h)
        yield
    finally:
        for k in lent:
            B.HOLLOW_DEVICE.pop(k, None)
        for a, bid, meta in laid:
            w.set(a[0], a[1], a[2], bid, meta)
        for d, old in was:
            for nid in [o for o in d.get("occ") or () if o]:
                n = x.mgr.active.get(nid)
                if n is not None and (n.d.get("ahold") or {}).get("dev") == d["id"]:
                    x.H.devices.release(n, "transfer")
            occ = d["occ"]
            d.clear()
            d.update(old)
            d["occ"] = [None] * len(old["occ"]) if occ is not old["occ"] else occ
        C.forget(x.H, x.h)


def off(dev, d, m=8.0):
    """Is this machine's stand a walk away from that one's?  (Side by side, a Keeper hands her across in a breath.)"""
    return dev is None or abs(d["stand"][0] - dev["stand"][0]) + abs(d["stand"][2] - dev["stand"][2]) >= m


def free_dev(x, kinds, deck, not_in=(), away=None):
    """An empty machine of these kinds on the deck with a stand (a walk away from `away`), the nearest to the hive's middle
    first - or None."""
    ds = [d for d in x.h["devices"].values() if d["kind"] in kinds and C.deck_of(x.h, d) == deck and d.get("stand")
          and not d.get("broken") and not any(d.get("occ") or ()) and d["id"] not in not_in and off(away, d)]
    return min(ds, key=lambda d: (abs(d["stand"][0] - x.h["x"]) + abs(d["stand"][2] - x.h["z"]), d["id"]), default=None)


def captive(x, dev, taken=()):
    """One of the hive's captives in the world, put into this machine - awake, whole, nothing on her mind yet."""
    H, h, mgr = x.H, x.h, x.mgr
    for nid in h.get("captives") or ():
        n = mgr.active.get(nid) or H.activate(nid, mid(dev["stand"]))
        if n is None or nid in taken or n.d.get("tether") or n.d.get("crown") or \
                D.KINDS[(n.d.get("ahold") or {}).get("kind", dev["kind"])].slots == 0:
            continue
        mend(n)
        if H.devices.put(n, dev["id"], None, by=h.get("cantor")) is None:
            n.d.pop("failing", None)
            return n
    return None


def mend(n):
    b = n.body
    b.blood, b.dehyd, b.starve, b.temp = b.blood_max, 0.0, 0.0, 37.0
    b.energy, b.hunger, b.thirst = 0.8, 0.1, 0.1
    b.effects[:] = []
    for p in b.parts.values():
        p["bleed"] = 0.0
        p["hp"] = p.get("max", p["hp"])
    n.mind.emotions["fear"] = 0.0


def order_to(x, her, to, prio=1, why="need", call=None):
    now = round(x.s.clock.t, 1)
    o = {"id": her.id, "to": to, "why": why, "t": now, "t0": now, "prio": prio, "fb": [], "after": None, "call": call, "legs": None}
    x.h["orders"].append(o)
    return o


def act(x, uid):
    br = x.mgr.brains.get(uid)
    return br.current if br is not None else None


def stage(x, nid):
    return ((x.mgr.index.get(nid) or {}).get("taken") or {}).get("stage")


def w_index(x, seed):
    """C1's other half: no caste looks through the hive's machines, and what the index has is what they are offered."""
    from sentient.hollow import alien_mind as AM

    class Counted(dict):
        n = 0

        def __iter__(self):
            Counted.n += 1
            return dict.__iter__(self)

        def keys(self):
            Counted.n += 1
            return dict.keys(self)

        def values(self):
            Counted.n += 1
            return dict.values(self)

        def items(self):
            Counted.n += 1
            return dict.items(self)
    H, h = x.H, x.h
    wheel = next(d for d in h["devices"].values() if d["kind"] == "dynamo")
    st0 = copy.deepcopy(wheel.get("st"))
    wheel.setdefault("st", {})["jam"] = True
    H.devices.touch(wheel)
    C.on_touch(H, wheel)
    C.beat(H, h, 1.0, H.now(), True)
    real, per, offered = h["devices"], {}, set()
    h["devices"] = Counted(real)
    C.ids(H, h)                             # (their table by kind and deck is made once, when a machine is grown or gone)
    try:
        for uid in h["units"]:
            n, br = x.mgr.active.get(uid), x.mgr.brains.get(uid)
            if n is None or br is None:
                continue
            out = []
            Counted.n = 0
            AM.candidates(br, x.mgr, n, out, lambda sc, cls, why, **kw: out.append([sc, cls, why, kw]), {})
            c = n.d["hollow"]["caste"]
            per[c] = max(per.get(c, 0), Counted.n)
            offered |= {c for o in out if isinstance(o[3].get("chore"), dict) and o[3]["chore"]["job"] == "unjam"}
    finally:
        h["devices"] = real
        wheel["st"] = st0
        H.devices.touch(wheel)
        C.on_touch(H, wheel)
    check(len(per) == 9 and not any(per.values()), "C1 all nine castes think without a look through the hive's %d machines "
          "(times each went through the table: %s)" % (len(real), per))
    check(offered == {"wright"}, "... and a wheel at a standstill is offered to its Wrights (%s)" % sorted(offered))


def w_cost(x, seed):
    """C8, and the castes at work: what a crew of 24 does in a while, and what its minds cost."""
    from sentient.ai import brain as BR
    h, mgr = x.h, x.mgr
    cost, tally = [0.0], {}
    keep = BR.Brain.decide, BR.Brain.step

    def timed(fn):
        def run(self, ctx, *a, **k):
            if self.npc.d.get("species") != "hollow":
                return fn(self, ctx, *a, **k)
            t = time.thread_time()                 # (the processor's time of this thread: the machine is shared)
            try:
                return fn(self, ctx, *a, **k)
            finally:
                cost[0] += time.thread_time() - t
        return run
    BR.Brain.decide, BR.Brain.step = timed(keep[0]), timed(keep[1])
    n = [0]

    def look(i):
        us = [mgr.active[u] for u in h["units"] if u in mgr.active]
        n[0] += 5 * len(us)
        for u in us:
            cur = act(x, u.id)
            t = tally.setdefault(u.d["hollow"]["caste"], {})
            t[cur.name if cur else None] = t.get(cur.name if cur else None, 0) + 1
    try:
        ticks(x, 800, look)
    finally:
        BR.Brain.decide, BR.Brain.step = keep
    ms = cost[0] * 1000.0 / max(1, n[0])
    for c in sorted(tally):
        print("     %-9s %s" % (c, ", ".join("%s %d" % kv for kv in sorted(tally[c].items(), key=lambda kv: -kv[1]))))
    check(ms <= 1.0, "C8 a mind of theirs costs %.3f ms of CPU a tick (%d alien ticks, %d people)" % (ms, n[0], len(h["units"])))
    own = {"wright": ("hollow_tend",), "drone": ("hollow_post", "hollow_tend", "hollow_haul", "hollow_deposit", "hollow_goods"),
           "keeper": ("hollow_post", "hollow_order", "hollow_feed", "hollow_tend", "hollow_call", "hollow_handoff"),
           "sentinel": ("hollow_patrol", "hollow_post")}
    for c, names in own.items():
        t = tally.get(c) or {}
        k, tot = sum(t.get(a, 0) for a in names), max(1, sum(t.values()))
        check(k >= 0.6 * tot, "the %ss are at their caste's work (%d of %d looks)" % (c, k, tot))


# ---------------------------------------------------------------------- the tube, the bells, a seat, a breath: stand-ins that
# keep the contracts their packages keep (runs of D1.6, D3.4, D5.1, D5.2): what is tested is the castes' side of each
FLIGHT = 8.0


def tube_kind():
    class Tube(D.Kind):
        """A station: it sends whoever sits in it to another, when the far deck's Keeper is promised; the car docks after
        FLIGHT, shut; `meet` lets the air in."""
        kind, slots, holds, capacity, pose = "tt_tube", 1, True, False, "berth"
        needs_power, draw, passage, stasis = False, 0.0, True, False
        verbs = {"free": "release"}
        stuck, sent = False, []

        def send(self, H, hive, dev, slot, to, by=None):
            nid = dev["occ"][slot]
            ok = C.launch_ok(H, hive, nid)
            Tube.sent.append({"id": nid, "from": dev["id"], "to": to, "by": by, "t": H.now(), "ok": ok,
                              "far": C.reserved_keeper(H, hive, nid)})
            if not ok or Tube.stuck:
                return ok                           # (stuck: it will go when there is breath again)
            st = H.devices.get(to)[1]
            if H.devices.transfer(H.s.npcs.active[nid], to, None, by) is not None:
                return False
            st["st"].update({"dock": 0, "eta": H.now() + FLIGHT})
            return True

        def meet(self, H, hive, dev, by=None, **kw):
            dev["st"]["dock"] = 2
            return True
    return Tube


TUBE = dict(slots=1, holds=True, session={"kind": "transit", "cap_h": 2.0, "min_h": 0.0}, st={"dock": 2, "eta": 0.0},
            chores=[{"job": "meet", "caste": ("keeper",), "when": [["dev.st.dock", "==", 1]], "w": 1.2, "dur": 1.6,
                     "anim": "work", "needs": {}, "fn": "meet", "unseen_h": None, "claim": "dev", "ttl": 60.0}])


def dock(x, st):
    """The car in the tube comes in when its time is up (the Throatway's own step)."""
    if st["st"].get("dock") == 0 and x.H.now() >= float(st["st"].get("eta") or 0.0):
        st["st"]["dock"] = 1


def room(x, kinds, deck, not_in=(), away=None):
    """free_dev - or, all of them taken, one whose occupant is let go to a berth first."""
    d = free_dev(x, kinds, deck, not_in, away)
    if d is not None:
        return d
    for d in sorted(x.h["devices"].values(), key=lambda d: d["id"]):
        if d["kind"] in kinds and C.deck_of(x.h, d) == deck and d.get("stand") and not d.get("broken") and d["id"] not in not_in \
                and off(away, d):
            for nid in [o for o in d["occ"] if o]:
                n = x.mgr.active.get(nid)
                b = free_dev(x, ("berth",), 1, not_in)
                if n is None or b is None or x.H.devices.put(n, b["id"], None, by=x.h.get("cantor")) is not None:
                    break
            if not any(d["occ"]):
                return d
    return None


def keepers(x):
    return [u for u in x.H.units_of(x.h, "keeper") if u in x.mgr.active]


def w_capsule(x, seed):
    """C4: an order across the decks goes by the tube - the near Keeper brings her to the station and she leaves only once a
    Keeper of the far deck is promised; he meets the car, opens it, takes her by the cord and brings her where the order
    says.  A capsule that has not left within a game hour re-opens the decision (audit F3)."""
    from sentient.hollow import alien_actions as AA
    from sentient.hollow import cantor as CT
    H, h = x.H, x.h
    Tube = tube_kind()
    works = ("cocoon", "loom")
    s3 = room(x, works, 3)
    frm = room(x, works, 3, (s3["id"],))
    s1 = room(x, ("berth",), 1)
    to = room(x, ("berth",), 1, (s1["id"],), away=s1)        # (the berths last: whoever sat in the others was moved to one)
    with alone(x), standins(x, ("tt_tube", Tube, TUBE)), \
            turned(x, (s3, "tt_tube", 1, {"dock": 2, "eta": 0.0}), (s1, "tt_tube", 1, {"dock": 2, "eta": 0.0})):
        her = captive(x, frm)
        if not check(her is not None and len(C.stations(H, h)) == 2, "C4 a captive in %s, stations on decks 3 and 1" % frm["id"]):
            return
        o = order_to(x, her, to["id"], why="need:berth")
        ev = {"loose": 0, "tend": set(), "cords": []}
        t0 = H.now()

        def look(i):
            now = H.now()
            dock(x, s1)
            ah, by = her.d.get("ahold") or {}, (her.d.get("tether") or {}).get("by")
            if by and (not ev["cords"] or ev["cords"][-1] != by):
                ev["cords"].append(by)
            ev["loose"] += stage(x, her.id) == "loose"
            for u in keepers(x):
                cur = act(x, u)
                if cur is not None and cur.name == "hollow_handoff" and cur.kw.get("target") == her.id:
                    ev.setdefault("meets", (u, round(now - t0)))
                    t = C.tend_of(x.mgr.active[u])
                    if t:
                        ev["tend"].add((t["k"], t["j"]))
            if s1["st"]["dock"] == 2 and Tube.sent and "open" not in ev:
                ev["open"] = round(now - t0)
            return ah.get("dev") == to["id"]
        done = ticks(x, 7000, look)
        sent = Tube.sent[:]
        near_ = ev["cords"][0] if ev["cords"] else None
        check(len(sent) == 1 and sent[0]["from"] == s3["id"] and sent[0]["to"] == s1["id"] and sent[0]["by"] == near_ and sent[0]["ok"],
              "C4 the near Keeper (%s) brought her to the station, and the capsule left with her: %s" % (near_, sent[:2]))
        far_ = sent[0]["far"] if sent else None
        check(far_ is not None and far_ != near_, "... only once a Keeper of the far deck was promised to her (%s, home deck %s)"
              % (far_, C.home_deck(H, h, far_) if far_ else None))
        check((ev.get("meets") or (None,))[0] == far_ and ("tt_tube", "meet") in ev["tend"] and "open" in ev,
              "... he met the car with his hand at its hatch, and opened it (%s; tend %s; open after %s s)"
              % (ev.get("meets"), sorted(ev["tend"]), ev.get("open")))
        check(done is not None and ev["cords"][-1:] == [far_] and len(ev["cords"]) == 2,
              "... took her by his own cord and she is where the order said (%s after %.0f s; cords %s)"
              % ((her.d.get("ahold") or {}).get("dev"), H.now() - t0, ev["cords"]))
        check(ev["loose"] == 0 and AA.order_of(h, her.id) is None, "... never loose on the way (%d looks), and the order is done "
              "with (%s)" % (ev["loose"], AA.order_of(h, her.id)))

        # a capsule that does not leave
        Tube.stuck, Tube.sent[:] = True, []
        o = order_to(x, her, frm["id"], why="need:%s" % frm["kind"])
        s1["st"]["dock"] = 2
        got = ticks(x, 5000, lambda i: (her.d.get("ahold") or {}).get("dev") == s1["id"])
        now = H.now()
        cs = CT._cs(h)
        kept = AA.riding(o, her, now + 40.0)
        x.s.clock.t = float(o.get("ride") or now) + 1.0 * GH + 1.0
        CT._orders_v2(H, h, cs, H.now())
        check(got is not None and kept and not AA.riding(o, her, H.now()) and AA.order_of(h, her.id) is None,
              "C4 a capsule that stays at the station: her ride holds for 40 s and is none after a game hour, and the Cantor "
              "thinks again (boarded %s, order now %s)" % (got is not None, AA.order_of(h, her.id)))
        o = order_to(x, her, frm["id"], why="need:%s" % frm["kind"])
        Tube.stuck = False
        s3["on"] = s1["on"] = False                  # (no breath in the tube at all: by the stairs)
        got = ticks(x, 3000, lambda i: bool((her.d.get("tether") or {}).get("by")))
        check(got is not None and not her.d.get("ahold"), "... and a Keeper takes her out of it by the cord (%s)"
              % ((her.d.get("tether") or {}).get("by"),))


def bell_kind():
    class Bell(D.Kind):
        kind, slots, holds, capacity = "tt_bell", 0, False, False
        verbs = {}
        rung = []

        def pattern_of(self, hive, order):
            return "arches"

        def play(self, H, hive, dev, pattern, by=None):
            Bell.rung.append((pattern, by))
            return True
    return Bell


def w_bells(x, seed):
    """C5: at the Carillon's call a hushed woman who was taught the pattern gets up and walks there by herself; one who is
    her own does not, and is led by hand; and a wedged striker calls nobody."""
    from sentient.hollow import alloc as AL
    H, h = x.H, x.h
    Bell = bell_kind()
    ds = []
    for _ in range(6):
        ds.append(room(x, ("berth",), 1, [d["id"] for d in ds]))
    bell, a, b, ga, gb, gc = ds
    roles = AL.ROLES["call"]
    AL.ROLES["call"] = ("tt_bell",)
    try:
        with alone(x), standins(x, ("tt_bell", Bell, dict(slots=0, holds=False, st={"wedge": 0}))), \
                turned(x, (bell, "tt_bell", 0, {"wedge": False})):
            hushed = captive(x, a)
            own = captive(x, b, (hushed.id,))
            minds = {hushed.id: (0.85, 0.9), own.id: (0.1, 0.9)}

            def keep():
                for n in (hushed, own):
                    m = n.d.setdefault("med", {})
                    m["hush"], m["calls"] = minds[n.id][0], {"arches": minds[n.id][1]}
                    n.mind.emotions["fear"] = 0.05
                    if n.d.get("ahold"):
                        n.d["ahold"]["resist"] = 0.0
            keep()
            order_to(x, hushed, ga["id"], call="arches")
            oo = order_to(x, own, gb["id"], call="arches")
            ev = {"cord": set(), "called": 0, "loose": 0, "tend": set(), "act": set()}

            def look(i):
                keep()
                for n in (hushed, own):
                    if (n.d.get("tether") or {}).get("by"):
                        ev["cord"].add(n.id)
                if C.called_of(hushed):
                    ev["called"] += 1
                    ev["act"].add((getattr(act(x, hushed.id), "name", None), hushed.anim))
                    ev["loose"] += stage(x, hushed.id) == "loose"
                for u in keepers(x):
                    t = C.tend_of(x.mgr.active[u])
                    if t and t["k"] == "tt_bell":
                        ev["tend"].add(t["j"])
                return (hushed.d.get("ahold") or {}).get("dev") == ga["id"] and own.id in ev["cord"]
            done = ticks(x, 6000, look)
            check(Bell.rung and Bell.rung[0][0] == "arches" and Bell.rung[0][1] in keepers(x) and ev["tend"] == {"call"},
                  "C5 a Keeper at the bells rings the arches' pattern (%s; tend %s)" % (Bell.rung[:2], sorted(ev["tend"])))
            check((hushed.d.get("ahold") or {}).get("dev") == ga["id"] and hushed.id not in ev["cord"] and ev["called"] > 3
                  and ev["loose"] == 0 and ev["act"] <= {("hollow_called", "walk"), ("hollow_called", "idle")},
                  "... the hushed one gets up and walks there by herself: %s, nobody's cord on her, nobody hunting her (%s)"
                  % ((hushed.d.get("ahold") or {}).get("dev"), sorted(ev["act"], key=str)))
            check(done is not None and own.id in ev["cord"] and oo.get("call") is None,
                  "... the other hums over it and stays: a Keeper leads her by hand")
            # the striker wedged
            n0 = len(Bell.rung)
            bell["st"]["wedge"] = True
            H.devices.touch(bell)
            C.on_touch(H, bell)
            order_to(x, hushed, gc["id"], call="arches")
            ev["called"] = 0
            ev["cord"].clear()
            got = ticks(x, 4000, lambda i: (look(i), hushed.id in ev["cord"])[1])
            check(got is not None and ev["called"] == 0 and len(Bell.rung) == n0,
                  "C5 its striker wedged: nobody is called, a Keeper leads her (cord %s, rung %d)" % (sorted(ev["cord"]), len(Bell.rung) - n0))
    finally:
        AL.ROLES["call"] = roles


def seat_kind():
    class Seat(D.Kind):
        kind, slots, holds, capacity, pose = "tt_calm", 1, True, False, "berth"
        needs_power, draw = False, 0.0
        verbs = {"free": "release"}
    return Seat


def breath_kind():
    class Breath(D.Kind):
        kind, slots, holds, capacity = "tt_breath", 0, False, False
        verbs = {}
        out = []

        def breathe(self, H, hive, dev, by=None, nid=None, **kw):
            Breath.out.append((by, nid))
            return True
    return Breath


BREATH = dict(slots=0, holds=False, st={"dq": 0.0},
              chores=[{"job": "breathe", "caste": ("keeper",), "when": [["dev.st.dq", ">=", 0.6]], "w": 0.8, "dur": 4.0,
                       "anim": "work", "needs": {}, "fn": "breathe", "unseen_h": None, "claim": "dev", "ttl": 60.0}])


def w_distress(x, seed):
    """C6: a terror that does not pass, seen by a Keeper, brings her a seat at a Consoler - and with none to be had a breath
    over her hall; a ward's own disquiet brings the breath too."""
    from sentient.hollow import alien_actions as AA
    from sentient.hollow import alloc as AL
    from sentient.hollow import captive_mind as CM
    H, h, mgr = x.H, x.h, x.mgr
    Breath = breath_kind()
    bed = room(x, ("berth",), 1)
    seat = room(x, ("berth",), 1, (bed["id"],), away=bed)
    cen = room(x, ("berth",), 1, (bed["id"], seat["id"]))
    roles = AL.ROLES["calm"]
    AL.ROLES["calm"] = ("tt_calm",)
    try:
        with alone(x), standins(x, ("tt_calm", seat_kind(), dict(slots=1, holds=True)), ("tt_breath", Breath, BREATH)), \
                turned(x, (seat, "tt_calm", 1, {}), (cen, "tt_breath", 0, {"dq": 0.0})):
            her = captive(x, bed)
            k = min((mgr.active[u] for u in keepers(x)), key=lambda n: AA.way(h, n.pos, her.pos))
            for u in keepers(x):                    # (one Keeper by her: whoever sees is whoever is told)
                n = mgr.active[u]
                put(x, n, mid(bed["stand"]) if n is k else mid(n.d["hollow"]["home"]))
            ev = {"t": None, "told": None}

            def scared(i):
                rt = H.devices._rt(her, H.now())
                CM._force(rt, "berth", "panic", 5.0, H.now())
                rt["cm"] = "panic"
                her.mind.emotions["fear"] = 0.9
                if AA.hd(k.pos, her.pos) > 3.0 and act(x, k.id) is not None and act(x, k.id).name != "hollow_order":
                    put(x, k, mid(bed["stand"]))
                k.yaw = math.atan2(-(her.pos[0] - k.pos[0]), -(her.pos[2] - k.pos[2]))
                if ev["t"] is None and any(pc.get("id") == her.id for pc in k.percepts or ()):
                    ev["t"] = H.now()               # (first seen)
                o = AA.order_of(h, her.id)
                if o is not None:
                    ev["told"] = (o["why"], o["to"], o["after"], o["prio"], round(H.now() - (ev["t"] or H.now())))
                return o is not None
            got = ticks(x, 2400, scared)
            t = ev["told"] or (None,) * 5
            check(got is not None and t[:3] == ("frantic", seat["id"], bed["id"]) and t[4] >= 18,
                  "C6 a terror that goes on under a Keeper's eyes: after %s s of it an order to the calm seat, and back to her "
                  "machine after (%s)" % (t[4], t[:4]))
            check((((h["eco"].get("cantor") or {}).get("after") or {}).get(her.id) or {}).get("dev") == bed["id"],
                  "... the Cantor remembers where she goes back to")
            h["orders"] = []
            for u in keepers(x):                    # (whoever had set out on that order: back to his own work)
                if (getattr(act(x, u), "kw", None) or {}).get("target") == her.id:
                    put(x, mgr.active[u], mid(mgr.active[u].d["hollow"]["home"]))
            put(x, k, mid(bed["stand"]))
            if (her.d.get("ahold") or {}).get("dev") != bed["id"]:
                captive_back = H.devices.put(her, bed["id"], None, by=h.get("cantor"))
                check(captive_back is None, "(back in her machine for the next: %s)" % captive_back)
            # no seat to be had
            seat["on"] = False
            C.table(H, h, "told").clear()
            C.table(H, h, "frantic").clear()
            ev.update(t=None)
            asked = ticks(x, 3000, lambda i: (scared(i), bool(Breath.out))[1])
            check(asked is not None and Breath.out[0] == (k.id, her.id) and AA.order_of(h, her.id) is None,
                  "C6 no seat free: he breathes the Censer over her hall instead (%s), and no move is ordered" % Breath.out[:2])
            ticks(x, 400, scared)
            check(len(Breath.out) == 1, "... once: whoever else sees her does not do it over again (%s)" % Breath.out[:3])
            check(not her.d.get("crown") and (her.d.get("ahold") or {}).get("dev") == bed["id"],
                  "... a breath, and nothing harder: she is where she was, no crown on her")
            # a ward's disquiet by itself
            Breath.out[:] = []
            CM._force(H.devices._rt(her, H.now()), "berth", "watch", 1.0, H.now())
            her.ahold_rt["cm"] = "watch"
            her.mind.emotions["fear"] = 0.1
            cen["st"]["dq"] = 0.9
            H.devices.touch(cen)
            C.on_touch(H, cen)
            calm = ticks(x, 3000, lambda i: bool(Breath.out))
            check(calm is not None and Breath.out[0][1] is None and Breath.out[0][0] in keepers(x),
                  "C6 a ward's disquiet: a Keeper breathes the Censer (%s)" % Breath.out[:2])
    finally:
        AL.ROLES["calm"] = roles


def w_floor(x, seed):
    """Audit D1(b) and (d): on each deck, every Keeper with somebody on his cord and the decks in SHED, a woman the vital
    floor let out: a Keeper lets go of what he does and comes, whatever deck he is on; nobody dies, and no vital of hers
    goes on from where the floor let her go."""
    from sentient.hollow import alien_actions as AA
    from sentient.hollow import cantor as CT
    from sentient.hollow import devices as DV
    H, h, mgr = x.H, x.h, x.mgr
    pw = h["eco"]["power"]
    was = copy.deepcopy({k: pw[k] for k in ("bank", "band", "failed")})
    kinds = {1: ("berth", "memory", "echo"), 2: ("frame", "organ"), 3: ("cocoon", "loom")}
    try:
        with alone(x):
            for deck in (1, 2, 3):
                pw["bank"], pw["band"], pw["failed"] = [0.2] * 3, ["shed"] * 3, [False] * 3
                h["orders"] = []
                C.table(H, h, "floor").clear()
                dev = room(x, kinds[deck], deck)
                her = captive(x, dev)
                if not check(her is not None, "D1 a captive for deck %d" % deck):
                    continue
                busy, used = 0, {her.id}
                for u in keepers(x):                # each with one of the captives on his cord, on an errand
                    n = mgr.active[u]
                    put(x, n, mid(n.d["hollow"]["home"]))
                    o = next((mgr.active[c] for c in h["captives"] if c in mgr.active and c not in used
                              and not mgr.active[c].d.get("crown")), None)
                    if o is None:
                        continue
                    used.add(o.id)
                    mend(o)
                    if o.d.get("ahold"):
                        H.devices.release(o, "transfer", by=u)
                    put(x, o, [n.pos[0] + 0.6, n.pos[1], n.pos[2]])
                    AA.tether(H, o, u, sling=None)
                    if mgr.brains[u].switch(AA.HollowLead(target=o.id, to="pen"), mgr):
                        busy += 1
                her.body.dehyd = 0.51               # (past the hard mark: 0.5)
                her.body.thirst = 1.0
                DV.mark_failing(H, her, "water", H.now())
                asked = CT.ask(H, h, dev, her.id, "failing:water")      # (as the floor does: asked while the machine has her ...)
                o = AA.order_of(h, her.id) or {}
                t0 = H.now()
                H.devices.release(her, "floor")                         # (... and let out when it can wait no longer)
                at = {"v": her.body.dehyd, "worst": her.body.dehyd, "cord": None, "by": None, "there": None}

                def look(i):
                    at["worst"] = max(at["worst"], her.body.dehyd)
                    by = (her.d.get("tether") or {}).get("by")
                    if by and at["cord"] is None:
                        at["cord"], at["by"] = H.now() - t0, by
                    ah = her.d.get("ahold")
                    if ah and at["there"] is None:
                        at["there"] = H.now() - t0
                    return bool(ah) or not her.alive
                ticks(x, 5000, look)
                kd = (her.d.get("ahold") or {}).get("kind")
                check(asked and o.get("prio") == 3 and str(o.get("why")).startswith("failing") and busy >= 5,
                      "D1 deck %d in SHED, %d of %d Keepers with somebody on the cord: the floor's order stands (%s to %s)"
                      % (deck, busy, len(keepers(x)), o.get("why"), o.get("to")))
                check(her.alive and at["cord"] is not None and at["cord"] <= 1.0 * GH,
                      "... a Keeper (home deck %s) let go of his errand and had her in %s s (<= 1 game hour)"
                      % (C.home_deck(H, h, at["by"]) if at["by"] else None, at["cord"] and round(at["cord"])))
                check(her.alive and at["there"] is not None and kd is not None and D.KINDS[kd].recovery,
                      "... she is in a place of recovery after %s s (%s)" % (at["there"] and round(at["there"]), kd))
                check(at["worst"] <= at["v"] + 0.05 and at["worst"] < DV.FLOOR["water"][3],
                      "... and her body went no further than %.3f (let out at %.3f; lethal %.1f)"
                      % (at["worst"], at["v"], DV.FLOOR["water"][3]))
    finally:
        pw.update(was)


def w_hands(x, seed):
    """The rest of what is theirs to do, each seen through: a fault in view mended by the Wright who comes for it; a crate
    carried up the stairs while the tube has no breath; a crown that slipped, settled; a Mask at its glass; the hive's
    people standing still when its rhythm stops, and one of them at the column after; an order out of the world for a woman
    who was let go meanwhile."""
    from sentient.ai import nav
    from sentient.hollow import alien_actions as AA
    from sentient.hollow import alien_mind as AM
    from sentient.hollow import background as BG
    from sentient.hollow import cantor as CT
    from sentient.hollow import growth as GR
    from sentient.hollow import holds as HOLDS
    from sentient.hollow import logistics as LG
    H, h, mgr = x.H, x.h, x.mgr

    def doing(name, caste):
        """(unit, action) of the first of that caste at this."""
        for u in H.units_of(h, caste):
            cur = act(x, u)
            if cur is not None and cur.name == name:
                return u, cur
        return None, None
    with alone(x):
        # ---- a fault in view
        dev = free_dev(x, ("frame", "organ", "cradle"), 2) or room(x, ("frame",), 2)
        GR._fault(H, h, dev, H.now())
        C.refresh(H, h, dev, H.now())
        need = {k: v for k, v in GR.needs_of("repair", dev).items() if v}
        had = {k: ECO.stock_of(h, k) for k in need}
        ev = {"by": None}

        def mending(i):
            u, cur = doing("hollow_tend", "wright")
            for u in H.units_of(h, "wright"):
                n = mgr.active.get(u)
                t = C.tend_of(n) if n is not None else None
                if t and t["j"] == "repair" and t["k"] == dev["kind"]:
                    ev["by"], ev["d"] = u, AA.hd(n.pos, AA.centre(dev["stand"]))
            return not dev.get("fault")
        got = ticks(x, 6000, mending)
        check(got is not None and ev["by"] is not None and ev["d"] <= 2.0 and C.home_deck(H, h, ev["by"]) == 2,
              "K a fault in view (%s): a Wright of its deck comes and mends it with its own hands (%s after %s ticks, %.1f m from its stand)"
              % (dev["id"], ev["by"], got, ev.get("d", -1.0)))
        check(bool(need) and all(ECO.stock_of(h, k) <= had[k] - v + 1e-6 for k, v in need.items()) and dev.get("wear") == 0.0,
              "... out of the hive's stores: %s" % {k: (round(had[k], 2), round(ECO.stock_of(h, k), 2)) for k in need})
        # ---- a crate up the stairs
        h["eco"]["line"]["pneuma"] = 0.0
        had = {k: ECO.stock_of(h, k) for k in ("plates", "silk")}
        LG.gullet_put(h, 3, {"n": {"plates": 4, "silk": 3}, "q": []})
        ev = {"tend": set(), "decks": set()}

        def crate(i):
            h["eco"]["line"]["pneuma"] = 0.0
            h["eco"].setdefault("fb", {})["walk"] = {"tag": False, "by": None}      # (the ledger's own word for it: economy.fallbacks)
            for u in H.units_of(h, "drone"):
                n = mgr.active.get(u)
                if n is not None and n.d["hollow"].get("crate"):
                    ev["decks"].add(C.deck_at(h, n.pos))
                    ev["by"] = u
                    t = C.tend_of(n)
                    if t:
                        ev["tend"].add((t["k"], t["j"]))
            return ECO.stock_of(h, "plates") >= had["plates"] + 4 and ECO.stock_of(h, "silk") >= had["silk"] + 3
        got = ticks(x, 9000, crate)
        check(got is not None and ("gullet", "haul") in ev["tend"] and ev["decks"] >= {1, 2, 3},
              "K the tube without breath: a Drone (%s) carries the crate from deck 3 up to the Vault Hall in its arms (decks %s, tend %s, "
              "%s ticks)" % (ev.get("by"), sorted(ev["decks"]), sorted(ev["tend"]), got))
        h["eco"]["line"]["pneuma"] = 1.0
        h["eco"]["fb"].pop("walk", None)
        # ---- a crown that slipped
        loom = room(x, ("loom",), 3)
        her = captive(x, loom)
        cr = (her.d.get("crown") if her is not None else None) or {}
        if check(bool(cr), "K a woman at a loom under a crown"):
            cr["g0"] = HOLDS.GRIP0 + 0.1
            C.table(H, h, "slipped")[her.id] = H.now()
            ev = {"d": 99.0, "tend": set()}

            def settling(i):
                u, cur = doing("hollow_settle", "keeper")
                if u is not None and cur.kw.get("target") == her.id:
                    n = mgr.active[u]
                    ev["by"] = u
                    ev["d"] = min(ev["d"], math.dist(n.pos, her.pos))
                    t = C.tend_of(n)
                    if t:
                        ev["tend"].add((t["k"], t["j"]))
                return her.id not in C.table(H, h, "slipped")
            ticks(x, 2400, settling)
            check(ev.get("by") and C.home_deck(H, h, ev["by"]) == 3 and ev["tend"] == {("loom", "round")},
                  "... a Keeper of her deck comes to her (%s; tend %s)" % (ev.get("by"), sorted(ev["tend"])))
            check(abs(cr["g0"] - (HOLDS.GRIP0 + 0.06)) < 1e-6 and her.d.get("crown") and not her.d.get("tether")
                  and (her.d.get("ahold") or {}).get("dev") == loom["id"] and ev["d"] > 0.7,
                  "... it is the crown he eases (%.2f), at arm's length (%.1f m): she stays where she was, no cord, nothing harder"
                  % (cr["g0"], ev["d"]))
        # ---- a Mask at its glass
        glass = room(x, ("berth",), 1)
        seat = nav.nearest_standable(x.s.world, glass["stand"][0] + 1, glass["stand"][1], glass["stand"][2] + 1, 2)

        class Glass(D.Kind):
            kind, slots, holds, capacity, pose, needs_power, draw = "mimic", 1, True, False, "berth", False, 0.0
            verbs = {"free": "release"}
        keep = copy.deepcopy({k: h.get(k) for k in ("known", "next_take", "missions")})
        with standins(x, ("mimic", Glass, dict(slots=1, holds=True))), turned(x, (glass, "mimic", 1, {})):
            glass["mask_seat"] = list(seat)
            her = captive(x, glass)
            h["known"] = h.get("known") or {str(x.s.towns[0]["id"]): {"how": "seeker", "t": H.now()}}
            h["next_take"], h["missions"] = H.now(), []
            for u in H.units_of(h, "mask"):
                m = mgr.active[u].d["hollow"]
                m["form"], m["mask"]["integrity"], m["task"] = "mask", 0.9, None
            ev = {}

            def looks(i):
                h["missions"] = []
                u, cur = doing("hollow_seat", "mask")
                if u is not None and cur.phase == "sit":
                    n = mgr.active[u]
                    ev.update(by=u, d=AA.hd(n.pos, mid(seat)), anim=n.anim, look=n.look)
                return bool(ev)
            got = ticks(x, 4000, looks)
            check(got is not None and ev["d"] < 1.0 and ev["anim"] == "sit" and ev["look"] == ("ent", her.id),
                  "K a Mask sits at the glass and watches her (%s)" % ev)
            if ev:
                H.devices.release(her, "transfer")
                gone = ticks(x, 200, lambda i: getattr(act(x, ev["by"]), "name", None) != "hollow_seat")
                check(gone is not None, "... and gets up when the chair before it is empty")
        h.update(keep)
        # ---- the rhythm stops
        heart = next(d for d in h["devices"].values() if d["kind"] == "frame" and d.get("stand"))
        ticks(x, 20)
        h["alarm"] = 0.7
        up = [mgr.active[u] for u in h["units"] if u in mgr.active and not mgr.active[u].body.unconscious]
        CT.heart_stop(H, h, heart)
        ticks(x, 10)
        at = {n.id: list(n.pos) for n in up}
        still = [n.id for n in up if getattr(act(x, n.id), "name", None) == "hollow_still"]
        ticks(x, 40)
        moved = max(math.dist(n.pos, at[n.id]) for n in up)
        check(len(still) == len(up) and moved < 0.05, "K the rhythm of the hive stops: all %d of them stand still where they are (%d of "
              "them; %.2f m moved in 2 s)" % (len(up), len(still), moved))

        def column(i):
            h["alarm"] = 0.7
            u, cur = doing("hollow_post", "sentinel")
            ev["posts"] = [u for u in H.units_of(h, "sentinel") if getattr(act(x, u), "name", None) == "hollow_post"
                           and list(act(x, u).spot) == list(heart["stand"])]
            return bool(ev["posts"])
        got = ticks(x, 1200, column)
        again = [n.id for n in up if getattr(act(x, n.id), "name", None) == "hollow_still"]
        check(got is not None and len(ev["posts"]) == 1 and not again,
              "... then they go on, and one Sentinel goes to stand before the column (%s)" % ev["posts"])
        h["alarm"] = 0.0
        ((h["eco"].get("cantor") or {}).pop("guard", None))
        # ---- out of the world: let go after the order was given
        two = []
        for _ in range(2):
            n = captive(x, room(x, ("berth",), 1, [t[1]["id"] for t in two]), [t[0] for t in two])
            two.append((n.id, h["devices"][n.d["ahold"]["dev"]]))
        away = x.s.player.pos[:]
        x.s.player.pos = [away[0] + 900.0, away[1], away[2]]
        for nid, _d in two:
            mgr.release(nid)
        out = all(nid not in mgr.active for nid, _d in two)
        pen = min(h["pens"], key=lambda p: (len(p.get("occ") or ()), p["id"]))
        now = H.now()
        h["orders"] = [{"id": nid, "to": "pen:" + pen["id"], "why": "need", "t": now, "prio": 1, "fb": [], "after": None, "call": None,
                        "legs": None} for nid, _d in two]
        H.devices.release_record(two[0][0], "freed", by="p")
        for _ in range(3):
            AM.bg_hive(H, h, 5.0, H.now(), False)
            BG.io_step(H, h)
        st = [stage(x, nid) for nid, _d in two]
        check(out and st == ["loose", "pen"] and two[0][0] not in pen["occ"] and two[1][0] in pen["occ"] and not h["orders"],
              "K out of the world too: the order for her who was let go meanwhile is not carried out, the other is in the pen (%s)" % st)
        x.s.player.pos = away


WORLD = [("C1", "no caste looks through the machines", w_index), ("C8", "the crew at work, and its cost", w_cost),
         ("C4", "across the decks by the tube", w_capsule), ("C5", "the Carillon's call", w_bells),
         ("C6", "a terror seen, a ward's disquiet", w_distress), ("D1", "the vital floor's order first", w_floor),
         ("K", "the rest of what is theirs to do", w_hands)]


def castes(x, seed, only=None):
    """The world sections on an open session (the kept world of a development run as well as a fresh one)."""
    p, g = x.s.player, x.h["a"]["gate_out"]
    p.pos = mid(g)
    p.body.immortal = True
    load_round(x.s, x.h["x"], x.h["z"], 4)
    crew = settle(x, seed)
    ticks(x, 40)
    up = [u for u in x.h["units"] if u in x.mgr.active]
    check(len(crew) == 24 and len(up) == len(x.h["units"]) == 24, "a small factory hive's crew of 24 in the world (%d of %d)"
          % (len(up), len(x.h["units"])))
    off = [(c["caste"], c["deck"]) for c in crew if C.deck_at(x.h, c["home"]) != c["deck"]]
    check(not off, "C7 in the generator's own hive too, everyone's home is on the deck it works (%s)" % off)
    for key, name, fn in WORLD:
        if only is None or key in only:
            section("%s. %s" % (key, name))
            try:
                fn(x, seed)
            except Exception:
                traceback.print_exc()
                check(False, "%s: the checks ran to the end" % key)


def world(seed, only=None):
    """A fresh small world with one factory hive, its ledger open, and the world sections on it."""
    from sentient.app import App
    from sentient.persist import writer
    data, app = tempfile.mkdtemp(prefix="hollow_castes2_"), None
    t0 = time.time()
    try:
        app = App(ROOT, data)
        app.settings["llm"]["enabled"] = False
        app.settings["gameplay"]["autosave_minutes"] = 0
        ok, _ = app.new_world({"name": "Castes", "seed": seed, "size": 2048, "party": False, "world": {"hollow": "off"}})
        while not (app.job.get("done") or app.job.get("error")):
            time.sleep(0.2)
        if not check(ok and not app.job.get("error"), "a small world (%s)" % (app.job.get("error") or "made")):
            return
        s = app.session
        s.stop()
        ws = FakeWS()
        s._handle(app.connect(ws), {"t": "join", "mature": True})
        ticks(X(s, s.hollow, {}, ws), 30)
        p = s.player
        near_ = sorted((t for t in s.towns if not t.get("destroyed")), key=lambda t: (t["x"] - p.pos[0]) ** 2 + (t["z"] - p.pos[2]) ** 2)
        h = next((h for h in (s.hollow.found_hive(t, random.Random(seed + i), "labor", "small") for i, t in enumerate(near_))
                  if h is not None), None)
        if not check(h is not None and C.gen_of(h) == 2, "a small factory hive founded (%s)" % ((h or {}).get("id"),)):
            return
        ECO.init_eco(h, s.hollow.plans[h["id"]], s.clock.t)
        h["eco"]["stock"].update({"plates": 60.0, "silk": 30.0, "gems": 8.0, "clotsilk": 12.0, "bloom": 8.0})
        print("     made in %.0f s" % (time.time() - t0), flush=True)
        castes(X(s, s.hollow, h, ws), seed, only)
    finally:
        try:
            if app is not None:
                app.unload()
        except Exception:
            traceback.print_exc()
        writer.flush()
        shutil.rmtree(data, ignore_errors=True)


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
        parts = [("U", "every live kind's chores (C2, C3)", every_kind), ("J", "the hive's own work (C2)", own_jobs),
                 ("C1", "the index", index_), ("C7", "the crews of the decks", crews),
                 ("T", "who goes for whom: the floor's asks, the tube's promises (D1, F3)", going), ("S", "slung behind whoever carries her", slung), ("H", "the crowns: the nerve line, a scream", crowns),
                 ("W", "a Mask's words", words)]
        for key, name, fn in parts:
            if only is None or key in only:
                section("%s. %s" % (key, name))
                fn(seed)
        if not unit_only and (only is None or only & {w[0] for w in WORLD}):
            section("a small world with a factory hive")
            world(seed, only)
    bad = errors_mine()
    check(not bad, "no errors: %s" % (bad[:3],))
    print("\n%d checks, %d failed, %.1f s" % (N[0], len(FAILS), time.time() - t0))
    if FAILS:
        for f in FAILS:
            print("FAIL " + f)
        sys.exit(1)
    print("ALL OK")


if __name__ == "__main__":                 # (required: the world's process pools import this file again)
    import multiprocessing
    multiprocessing.freeze_support()
    main(sys.argv[1:])
