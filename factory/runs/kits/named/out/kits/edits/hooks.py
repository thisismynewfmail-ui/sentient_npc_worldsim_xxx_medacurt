W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"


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


sub("sentient/hollow/economy.py", [
    # the row's stops, compiled once
    ('''        got = {f: K.field(kind, f, 2) for f in _ROW_FIELDS}
        got["key"] = kind
        _ROWS[key] = got
    return got
''', '''        got = {f: K.field(kind, f, 2) for f in _ROW_FIELDS}
        got["key"] = kind
        got["stop"] = _stop_fn(kind)
        _ROWS[key] = got
    return got


def _stop_fn(kind):
    """The kind's own stops (its row's `stops`) as one question - is any of them true of her? - compiled as the allocator
    compiles them (alloc: kd.stops_fn), or None for a kind without any.  A clause of chance never holds here: the ledger
    rolls no dice."""
    rules = K.field(kind, "stops", 2)
    try:
        return K.compile_rule({"any": list(rules)}) if rules else None
    except Exception:
        errors.report("the Hollow (economy): the stops of a kind's row", who=kind)
        return None
'''),
    # who is where: past a stop, and how much of the span her session still ran
    ('''def _occ_list(mgr, dev):
    lst = []
    for slot, nid in enumerate(dev.get("occ") or ()):
        if not nid:
            continue
        n = mgr.active.get(nid) if mgr is not None else None
        if n is not None:
            med = n.d.get("med") or {}
            ah = n.d.get("ahold") or {}
            sm = mgr.index.get(nid) or {}
            lst.append({"slot": slot, "nid": nid, "med": med, "ah": ah, "world": True,
                        "failing": bool(ah.get("ease")) or bool(sm.get("failing"))})
        else:
            sm = mgr.index.get(nid) or {} if mgr is not None else {}
            lst.append({"slot": slot, "nid": nid, "med": sm.get("med") or {}, "ah": None, "world": False,
                        "failing": bool(sm.get("failing"))})
    return lst


def occupancy(H, hive):
    """{dev id: [{"slot", "nid", "med", "ah", "world", "failing"}]} from dev["occ"], her record in the world and the
    index mirror out of it.  H None (a pure test): only who is where."""
    mgr = getattr(getattr(H, "s", None), "npcs", None)
    out = {}
    for dev in (hive.get("devices") or {}).values():
        lst = _occ_list(mgr, dev)
        if lst:
            out[dev["id"]] = lst
    return out


def occ_of(H, dev):
    """One device's occupancy as occupancy() reads it ({dev id: [entries]}) - what a kind's work passes to made(), and
    what made() reads by itself: one device's occupants, never the whole hive's (plan WP-ECONZ (e))."""
    lst = _occ_list(getattr(getattr(H, "s", None), "npcs", None), dev or {})
    return {dev.get("id"): lst} if lst else {}
''', '''def _occ_list(mgr, dev, hive=None, now=None, dtc=0.0):
    """dev's occupants as the ledger reads them.  "stop": she is past one of her machine's own stops (at_stop); "w": the
    share of the dtc clock seconds up to `now` that her session still ran - past its end nothing more is done to her
    (the framework's session clock), she waits in her place for her Keeper and makes nothing either."""
    lst = []
    sp = fix = None
    for slot, nid in enumerate(dev.get("occ") or ()):
        if not nid:
            continue
        n = mgr.active.get(nid) if mgr is not None else None
        if n is not None:
            med = n.d.get("med") or {}
            ah = n.d.get("ahold") or {}
            sm = mgr.index.get(nid) or {}
            o = {"slot": slot, "nid": nid, "med": med, "ah": ah, "world": True,
                 "failing": bool(ah.get("ease")) or bool(sm.get("failing"))}
            end = ah.get("end_t")
        else:
            sm = mgr.index.get(nid) or {} if mgr is not None else {}
            o = {"slot": slot, "nid": nid, "med": sm.get("med") or {}, "ah": None, "world": False,
                 "failing": bool(sm.get("failing"))}
            tk = sm.get("taken")
            end = tk.get("end_t") if isinstance(tk, dict) and tk.get("dev") in (None, dev.get("id")) else None
        if fix is None:
            sp, fix = row(dev.get("kind")) or {}, True
        fn = sp.get("stop")
        o["stop"] = fn is not None and mgr is not None and _past(fn, hive, dev, sm, n, o["med"], o["ah"], now)
        o["w"] = 1.0 if end is None or now is None or sp.get("recovery") else _share(_fin(end, now), now, dtc)
        lst.append(o)
    return lst


def _share(end, now, dtc):
    """The share of the dtc clock seconds up to `now` that lie before `end` (none left: whether it is still ahead)."""
    if end >= now:
        return 1.0
    return max(0.0, 1.0 - (now - end) / dtc) if dtc > 0 else 0.0


def _past(fn, hive, dev, sm, n, med, ah, now):
    """Does one of a kind's stops (fn: _stop_fn) hold for this woman - n: her NPC in the world, None out of it (what only
    her body or her face shows stops nothing there: nobody sees it, kindspec's rule)?"""
    tk = sm.get("taken") if isinstance(sm.get("taken"), dict) else {}
    t = _fin(now)
    try:
        return bool(fn({"med": med, "body": n.body if n is not None else None, "ah": ah, "dev": dev, "hive": hive,
                        "mind": (getattr(getattr(n, "mind", None), "emotions", None) or {}) if n is not None else None,
                        "taken": tk, "idx": sm, "notes": ((hive or {}).get("notes") or {}).get(sm.get("id")),
                        "ledger": ((hive or {}).get("ledger") or {}).get(sm.get("id")), "now": t,
                        "held_h": max(0.0, t - _fin(tk.get("t"), t)) / GAME_HOUR, "rng": None, "waive": None}))
    except Exception:
        errors.report("the Hollow (economy): a kind's stop read for a woman", who=dev.get("kind"))
        return False


def at_stop(H, hive, dev, who):
    """Is she past one of this machine's own stops (its row's `stops`: the rule that has the Cantor take her out at his
    next decision)?  The ledger counts no work of hers from then on; a kind's own work that draws on her, its panel and
    its look ask here too - "resting: she has given enough" is one reading everywhere.  who: her id, her NPC or her
    index entry."""
    sp = row((dev or {}).get("kind"))
    mgr = getattr(getattr(H, "s", None), "npcs", None)
    if sp is None or sp["stop"] is None or mgr is None or who is None:
        return False
    nid = who if isinstance(who, str) else who.get("id") if isinstance(who, dict) else getattr(who, "id", None)
    n, sm = mgr.active.get(nid), mgr.index.get(nid) or (who if isinstance(who, dict) else {})
    med = (n.d.get("med") if n is not None else sm.get("med")) or {}
    return _past(sp["stop"], hive, dev, sm, n, med, (n.d.get("ahold") or {}) if n is not None else None, _clock(H))


def _clock(H):
    try:
        return float(H.now())
    except Exception:
        return None


def _at_work(lst):
    """The occupants whose work counts: not failing, past none of her machine's stops, her session not over."""
    return [o for o in lst or () if not o["failing"] and not o.get("stop") and o.get("w", 1.0) > 0.0]


def occupancy(H, hive, now=None, dtc=0.0):
    """{dev id: [{"slot", "nid", "med", "ah", "world", "failing", "stop", "w"}]} from dev["occ"], her record in the world
    and the index mirror out of it (_occ_list; now, dtc: the span her work is weighed over - the clock as it stands
    without one).  H None (a pure test): only who is where."""
    mgr = getattr(getattr(H, "s", None), "npcs", None)
    now = _clock(H) if now is None else now
    out = {}
    for dev in (hive.get("devices") or {}).values():
        lst = _occ_list(mgr, dev, hive, now, dtc)
        if lst:
            out[dev["id"]] = lst
    return out


def occ_of(H, dev, hive=None, now=None, dtc=0.0):
    """One device's occupancy as occupancy() reads it ({dev id: [entries]}) - what a kind's work passes to made(), and
    what made() reads by itself: one device's occupants, never the whole hive's (plan WP-ECONZ (e))."""
    lst = _occ_list(getattr(getattr(H, "s", None), "npcs", None), dev or {}, hive, _clock(H) if now is None else now, dtc)
    return {dev.get("id"): lst} if lst else {}
'''),
    # the hooks: asked of a machine that runs, and never silently broken
    ('''    """The device's working units for a resource it makes or eats, each weighed by the per-worker factors its mult
    names (tone, grip: 2.7, inside the output sum).  A fixture (no slots) counts 1 while it runs; a kind module may
    answer itself (Kind.eco_units(hive, dev, res, occ_list) -> a number, None for this default)."""
    lst = occ.get(dev["id"]) or ()
    k = _kind(dev.get("kind"))
    fn = getattr(k, "eco_units", None) if k is not None else None
    if fn is not None:
        try:
            v = fn(hive, dev, res, lst)
            if v is not None:
                return max(0.0, _fin(v))
        except Exception:
            pass
    if not running(dev):
        return 0.0
''', '''    """The device's working units for a resource it makes or eats, each weighed by the per-worker factors its mult
    names (tone, grip: 2.7, inside the output sum) and by the share of the span her session ran.  A fixture (no slots)
    counts 1 while it runs; a kind module may answer itself (Kind.eco_units(hive, dev, res, occ_list) -> a number, None
    for this default; it weighs each entry's "stop" and "w" as it likes) - asked only while the machine runs: a stopped
    or jammed one makes nothing, whatever it holds, unless its kind says it answers for that too (Kind.eco_idle True)."""
    lst = occ.get(dev["id"]) or ()
    k = _kind(dev.get("kind"))
    runs = running(dev)
    if runs or getattr(k, "eco_idle", False):
        v = _asked(k, "eco_units", dev, hive, dev, res, lst)
        if v is not None:
            return max(0.0, _fin(v))
    if not runs:
        return 0.0
'''),
    ('''    working = [o for o in lst if not o["failing"]]
    if dev.get("kind") == "dynamo":
''', '''    working = _at_work(lst)
    if dev.get("kind") == "dynamo":
'''),
    ('''        f = _tone_f(dev.get("kind"), o["med"]) if tone else 1.0
        if grip:
            f *= _grip_f(hive, d)
        total += f
    return total


_KINDS_REF = []
''', '''        f = _tone_f(dev.get("kind"), o["med"]) if tone else 1.0
        if grip:
            f *= _grip_f(hive, d)
        total += f * o.get("w", 1.0)
    return total


def _asked(k, hook, dev, *args):
    """A kind's own answer to the ledger (its hook eco_units, eco_power, eco_reach, eco_signal ...), or None: it has none,
    or it broke - the row's rule stands in then and the hive goes on, but the fault is said (once) and counted as any
    error is: swallowed, it left a machine making nothing, or its row's flat rate, and nobody could tell why."""
    fn = getattr(k, hook, None) if k is not None else None
    if fn is None:
        return None
    try:
        return fn(*args)
    except Exception:
        errors.report("the Hollow (economy): %s.%s" % ((dev or {}).get("kind") or "?", hook), who=(dev or {}).get("id"))
        return None


_KINDS_REF = []
'''),
    ('''    occ = occ if occ is not None else occ_of(H, dev)
    return _fin(r) * workers(H, hive, dev, sp, res, occ) * rate(hive, dev) * h
''', '''    if occ is None:                                     # (up to dev["wt"]: the time this turn of it works to)
        occ = occ_of(H, dev, hive, _fin(dev.get("wt"), _clock(H)), h * GAME_HOUR)
    return _fin(r) * workers(H, hive, dev, sp, res, occ) * rate(hive, dev) * h
'''),
    ('''    k = _kind(dev.get("kind"))
    fn = getattr(k, "eco_power", None) if k is not None else None
    g = None
    if fn is not None:
        try:
            g = fn(hive, dev, occ.get(dev["id"]) or ())
        except Exception:
            g = None
    if g is None:
''', '''    k = _kind(dev.get("kind"))
    g = _asked(k, "eco_power", dev, hive, dev, occ.get(dev["id"]) or ()) \\
        if running(dev) or getattr(k, "eco_idle", False) else None
    if g is None:
'''),
    ('''        lst = _occ_list(self.mgr, dev)
        pin, pout''', '''        lst = _occ_list(self.mgr, dev, self.hive, self.t1, self.dtc)
        pin, pout'''),
    ('''            for o in (occ.get(dev["id"]) or ()):
                if o["failing"] or not running(dev):
                    continue
                nerve = clamp(''', '''            for o in _at_work(occ.get(dev["id"])):
                if not running(dev):
                    continue
                nerve = clamp('''),
    ('''            lst = [o for o in (occ.get(dev["id"]) or ()) if not o["failing"]]
            if lst and running(dev):
''', '''            lst = _at_work(occ.get(dev["id"]))
            if lst and running(dev):
'''),
    ('''                    for o in (occ.get(dev["id"]) or ()):
                        if o["failing"] or not running(dev):
                            continue
                        ns = clamp(''', '''                    for o in _at_work(occ.get(dev["id"])):
                        if not running(dev):
                            continue
                        ns = clamp('''),
    ('''            k = _kind(dev.get("kind"))
            fn = getattr(k, "eco_reach", None) if k is not None else None
            decks = None
            if fn is not None:
                try:
                    decks = [int(x) - 1 for x in fn(hive, dev)]
                except Exception:
                    decks = None
            for d in (decks if decks else [deck_index(dev)]):
''', '''            decks = [int(_fin(x)) - 1 for x in _asked(_kind(dev.get("kind")), "eco_reach", dev, hive, dev) or ()]
            for d in (decks or [deck_index(dev)]):
'''),
    ('''    with scope(hive) as sc:
        occ = occupancy(H, hive)
        devs = _devs(hive)
''', '''    with scope(hive) as sc:
        occ = occupancy(H, hive, now, dtc)
        devs = _devs(hive)
'''),
    ('''        occ = occupancy(H, hive)                        # (who is where as the window ends: it let women go, moved them,
''', '''        occ = occupancy(H, hive, now, h * GAME_HOUR)    # (who is where as the window ends: it let women go, moved them,
'''),
])

sub("sentient/hollow/background.py", [
    ('''        if on_step is not None:
            try:
                on_step(t0, t1)
''', '''        dev["wt"] = round(t1, 3)                    # (worked to here: what economy.made weighs her hours up to)
        if on_step is not None:
            try:
                on_step(t0, t1)
'''),
])
