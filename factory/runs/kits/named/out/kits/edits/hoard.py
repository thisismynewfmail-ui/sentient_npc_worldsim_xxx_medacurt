"""Item 11: the hoard's unsorted things by identity - counted, lifted, put where they belong.  argv[1]: the root."""
import sys
W = sys.argv[1].rstrip("/") + "/"


def sub(path, pairs):
    p = W + path
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        n = s.count(a)
        assert n == 1, (path, n, a[:100])
        s = s.replace(a, b)
    compile(s, p, "exec")
    open(p, "w", encoding="utf-8").write(s)
    print("ok", path, len(pairs))


sub("sentient/hollow/kindspec.py", [
    ('''    "hive.stock.": 0.0,             # hive["eco"]["stock"][res] (lumen: hive["lumen"]; res checked)
''', '''    "hive.stock.": 0.0,             # hive["eco"]["stock"][res] (HIVE_STOCK: hive[res]; hoard: hoard_left; res checked)
'''),
    ('''_WORLD_ONLY = ("body", "mind")
''', '''_WORLD_ONLY = ("body", "mind")
HIVE_STOCK = ("lumen", "faces", "money", "reach")       # the stocks that are the hive record's own fields, not eco's


def hoard_left(hive):
    """How many things of the hoard (hive["vault_q"]) nobody has sorted yet: what a hand may fetch from it.  The ones the
    router has kept - valuables, the Masks' bait - are not among them (logistics: eco["logi"]["sorted"])."""
    q = _get(hive, "vault_q")
    if not isinstance(q, list):
        return 0
    at = _get(_get(_get(hive, "eco"), "logi"), "sorted")
    n = 0
    for s in q[at if isinstance(at, int) and at > 0 else 0:]:
        if isinstance(s, dict) and isinstance(s.get("k"), str):
            k = s.get("n", 1)
            n += int(k) if isinstance(k, (int, float)) and 0 < k < 1e9 else 0
    return n
'''),
    ('''                if a == "stock" and b == "lumen":
                    return _get(hv, "lumen", d)
''', '''                if a == "stock" and b in HIVE_STOCK:
                    return _get(hv, b, d)
                if a == "stock" and b == "hoard":
                    return hoard_left(hv)
'''),
])
sub("sentient/hollow/economy.py", [
    ('''    if res == "water":
        return _fin(eco.get("water_u"), 0.0)
    return _fin((eco.get("stock") or {}).get(res), 0.0)


''', '''    if res == "water":
        return _fin(eco.get("water_u"), 0.0)
    if res == "hoard":
        return float(K.hoard_left(hive))                # (things by identity: logistics.take and lift hand them out)
    return _fin((eco.get("stock") or {}).get(res), 0.0)


'''),
    ('''    """Remove from the bank (never below 0); returns what was there to take."""
    if amount <= 0:
        return 0.0
''', '''    """Remove from the bank (never below 0); returns what was there to take."""
    if amount <= 0 or res == "hoard":                   # (a thing has an owner: logistics.take, never a number of them)
        return 0.0
'''),
])
sub("sentient/hollow/logistics.py", [
    ('''    hoard_add(hive, items, why, owner=None, frm=None)     hoard_route(hive, n_max) -> [routed]     belt_speed(hive)
''', '''    hoard_add(hive, items, why, owner=None, frm=None)     hoard_route(hive, n_max) -> [routed]     belt_speed(hive)
    unsorted(hive, n=None) -> [(i, stack)]    lift(hive, n, out, only=None) -> int    route_items(hive, items, by)    keep(hive, n)
'''),
    ('''def hoard_route(hive, n_max, by="drones"):
''', '''def unsorted(hive, n=None):
    """The hoard's things nobody has sorted yet, oldest first, at most n stacks: [(index in hive["vault_q"], the stack)].
    A look: nothing leaves, and the stacks are the hoard's own."""
    q = hive.get("vault_q")
    if not is_v2(hive) or not isinstance(q, list):
        return []
    out = []
    for i in range(_st(hive)["sorted"], len(q)):
        if n is not None and len(out) >= n:
            break
        if isinstance(q[i], dict) and isinstance(q[i].get("k"), str):
            out.append((i, q[i]))
    return out


def lift(hive, n, out=None, only=None):
    """Up to n of the hoard's oldest unsorted things taken in hand, by identity, into `out` (a list): a load for a Lexicon
    Well's tray, a chore's fetch.  only(stack): a choice among them.  What was lifted is the caller's to put away:
    route_items() where the hoard's router would, or hoard_add() back to the end of the queue.  Returns how many."""
    if not is_v2(hive):
        return 0
    srt = _st(hive)["sorted"]
    return _hoard_pop(hive, lambda s, i: i >= srt and isinstance(s.get("k"), str) and (only is None or bool(only(s))),
                      int(_fin(n)), out)


def keep(hive, n=1):
    """The oldest n unsorted stacks stay in the hoard as they are: sorted, a valuable now the Masks' bait.  How many."""
    got = min(max(0, int(_fin(n))), len(unsorted(hive)))
    if got:
        lg = _st(hive)
        lg["sorted"] = unsorted(hive, got)[-1][0] + 1
        lg["dirty"] = True
    return got


def route_items(hive, items, by="lexicon"):
    """These very things (lifted before) put where the hoard's router would put them: food, tools, medicine, coins and the
    hive's own products to their stocks, each remembered by identity; a valuable and anything odd back into the hoard,
    sorted.  Returns the records of what was routed out, as hoard_route does."""
    if not is_v2(hive):
        return []
    lg = _st(hive)
    q = hive.setdefault("vault_q", [])
    out = []
    for it in items or ():
        if not isinstance(it, dict) or not isinstance(it.get("k"), str) or int(_fin(it.get("n"), 1)) <= 0:
            continue
        it = dict(it, n=int(_fin(it.get("n"), 1)))
        c = klass(it)
        if c in (None, "bait"):
            q.insert(lg["sorted"], it)
            lg["sorted"] += 1
            lg["dirty"] = True
            continue
        out.append(_routed(hive, it, c, by))
    if len(q) > Q_MAX:                                  # (things came in while these were in hand: the bound holds)
        lg["sorted"] = max(0, lg["sorted"] - (len(q) - Q_MAX))
        del q[:len(q) - Q_MAX]
    return _remember(hive, out)


def _routed(hive, it, c, by):
    """One thing gone to its sink: the record of it."""
    rec = {"k": it["k"], "n": it["n"], "to": _route_one(hive, it, c), "t": round(_fin(hive["eco"].get("t")), 1), "by": by}
    for f in ("owner", "from"):
        if f in it:
            rec[f] = it[f]
    return rec


def _remember(hive, out):
    """The routed identities kept (the last ROUTED_MAX): a looted Lexicon tray can give a person's thing back."""
    if out:
        st = hive["eco"].setdefault("stats", {})
        rt = st.get("routed") if isinstance(st.get("routed"), list) else []
        rt.extend(out)
        st["routed"] = rt[-ROUTED_MAX:]
        _st(hive)["dirty"] = True
    return out


def hoard_route(hive, n_max, by="drones"):
'''),
    ('''    budget = int(_fin(n_max))
    out = []
    now = round(_fin(hive["eco"].get("t")), 1)
    while budget > 0''', '''    budget = int(_fin(n_max))
    out = []
    while budget > 0'''),
    ('''        budget -= k
        to = _route_one(hive, part, c)
        rec = {"k": part["k"], "n": k, "to": to, "t": now, "by": by}
        for f in ("owner", "from"):
            if f in part:
                rec[f] = part[f]
        out.append(rec)
    if out:
        st = hive["eco"].setdefault("stats", {})
        rt = st.get("routed") if isinstance(st.get("routed"), list) else []
        rt.extend(out)
        st["routed"] = rt[-ROUTED_MAX:]
        lg["dirty"] = True
    return out
''', '''        budget -= k
        out.append(_routed(hive, part, c, by))
    return _remember(hive, out)
'''),
    ('''    that kind; "bait" - the sorted valuables, oldest first; "hoard" - any item, oldest first; an item key - the hoard's
    items of it, oldest first, then its stock.''', '''    that kind; "bait" - the sorted valuables, oldest first; "hoard" - any item, the oldest unsorted first (lift), the bait
    last; an item key - the hoard's items of it, oldest first, then its stock.'''),
    ('''    if key == "hoard":
        return _hoard_pop(hive, lambda s, i: True, n, out)
''', '''    if key == "hoard":
        got = lift(hive, n, out)
        return got + _hoard_pop(hive, lambda s, i: True, n - got, out)
'''),
])
sub("tests/test_hollow_ground.py", [
    ('''  * days       a small, a medium''', '''  * hoard      the hoard's unsorted things: counted by the ledger and the rules, fetched (never the Masks' bait first),
               taken in hand by identity and put where the router would;
  * days       a small, a medium'''),
    ('''# ====================================================================== four days alone
''', '''@guarded
def hoard(seed=1):
    """The things taken from people, by identity: what a chore may ask for, take and put away."""
    from sentient.hollow import logistics as LG
    from sentient.items import items as I

    def fresh():
        H, hive, _ = world(0)
        hive["vault_q"] = []
        LG.hoard_add(hive, [I.make("ring_gold", 1)], "strip", owner="w1", frm="strip")
        LG.hoard_route(hive, 9)                                  # (her ring: kept, the Masks' bait)
        LG.hoard_add(hive, [I.make("bread", 2)], "raid", owner="t2", frm="raid")
        LG.hoard_add(hive, [I.make("wood_pickaxe", 1)], "raid", owner="t3", frm="raid")
        LG.hoard_add(hive, [I.make("gem_ruby", 1)], "raid", owner="t4", frm="raid")
        return H, hive

    def keys(hive):
        return [(s["k"], int(s.get("n", 1)), s.get("owner")) for s in hive["vault_q"]]

    def reads(hive, res, n):
        return K.compile_rule([["hive.stock.%s" % res, ">=", n]])({"hive": hive})
    H, hive = fresh()
    left = ECO.stock_of(hive, "hoard")
    check(left == 4 and LG._free(hive, "hoard") == 4 and reads(hive, "hoard", 4) and not reads(hive, "hoard", 5),
          "hoard: a chore's need of it can be met: the ledger and the rules count its unsorted things (%s of %d)"
          % (left, LG.stock_items(hive, "hoard")))
    odd = []
    hive.update(faces=2, money=7.0, reach=0.6)
    for res in K.STOCKS:
        v = ECO.stock_of(hive, res)
        if v > 0 and res != "lumen" and not (reads(hive, res, v) and not reads(hive, res, v + 0.01)):
            odd.append((res, v))
    check(not odd, "hoard: a rule reads every stock as the ledger does, the hive's own counters too (faces, money, reach) %s" % odd)
    out = []
    got = LG.take(hive, "hoard", 2, "use", out)
    check(got == 2 and [(s["k"], s["n"], s["owner"]) for s in out] == [("bread", 2, "t2")] and LG.stock_items(hive, "bait") == 1,
          "hoard: a load fetched is the oldest unsorted things, by identity (%s); the bait stays" % ([s["k"] for s in out],))
    got = LG.take(hive, "hoard", 9, "use", out)
    check(got == 3 and out[-1]["k"] == "ring_gold" and not hive["vault_q"] and LG._st(hive)["sorted"] == 0,
          "hoard: ... the bait goes last (%s)" % ([s["k"] for s in out],))
    n0 = dict(hive["eco"]["stock"])
    check(ECO.draw(hive, "hoard", 3.0) == 0.0 and hive["eco"]["stock"] == n0, "hoard: no number of nobody's things is drawn from it")

    # taken in hand, and put away
    H, hive = fresh()
    look = LG.unsorted(hive, 2)
    check([(i, s["k"]) for i, s in look] == [(1, "bread"), (2, "wood_pickaxe")] and look[0][1] is hive["vault_q"][1],
          "hoard: a look at its oldest unsorted things takes nothing")
    hand = []
    n = LG.lift(hive, 1, hand) + LG.lift(hive, 1, hand, only=lambda s: s["k"] == "gem_ruby") + LG.lift(hive, 1, hand,
                                                                                                      only=lambda s: s["k"] == "ring_gold")
    check(n == 2 and [(s["k"], s["n"], s["owner"], s["from"]) for s in hand] == [("bread", 1, "t2", "raid"), ("gem_ruby", 1, "t4", "raid")]
          and keys(hive) == [("ring_gold", 1, "w1"), ("bread", 1, "t2"), ("wood_pickaxe", 1, "t3")],
          "hoard: lifted by identity, a chosen one too, never one of the sorted (%s)" % (keys(hive),))
    food = ECO.stock_of(hive, "food")
    recs = LG.route_items(hive, hand, by="lexicon")
    check([(r["k"], r["to"], r["owner"], r["by"]) for r in recs] == [("bread", "food", "t2", "lexicon")]
          and ECO.stock_of(hive, "food") == food + 1 and hive["eco"]["stats"]["routed"][-1] == recs[-1]
          and keys(hive)[:2] == [("ring_gold", 1, "w1"), ("gem_ruby", 1, "t4")] and LG._st(hive)["sorted"] == 2
          and LG.stock_items(hive, "bait") == 2,
          "hoard: put away where the router would put them: the bread to the food, remembered as t2's; the ruby, a person's, "
          "kept sorted as bait (%s)" % (keys(hive),))
    check(LG.keep(hive, 1) == 1 and LG._st(hive)["sorted"] == 3 and [s["k"] for _, s in LG.unsorted(hive)] == ["wood_pickaxe"]
          and LG.keep(hive, 5) == 1 and LG.keep(hive, 1) == 0 and ECO.stock_of(hive, "hoard") == 0,
          "hoard: a thing kept as it is counts as sorted, and the next is the oldest then")


# ====================================================================== four days alone
'''),
    ('''hooks, spent, undone, stray, trays)
''', '''hooks, spent, undone, stray, trays, hoard)
'''),
])
