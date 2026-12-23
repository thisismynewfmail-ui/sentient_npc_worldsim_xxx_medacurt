import sys
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"


def sub(path, pairs):
    p = W + path
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        n = s.count(a)
        assert n == 1, (path, n, a[:90])
        s = s.replace(a, b)
    compile(s, p, "exec")
    open(p, "w", encoding="utf-8").write(s)
    print("ok", path, len(pairs))


sub("sentient/hollow/background.py", [
    ('''    moves_msg(H, hive, now=None, pos=None)   audit 2 #5:''',
     '''    fetch(H, hive, nid, to, ...)   the same for a woman loose out of the world: a Keeper's walk to her first (at_large)
    moves_msg(H, hive, now=None, pos=None)   audit 2 #5:'''),
    ('''def _stale(H, hive, m, sm):
    """Is her pending move stale?  She is loose now (let go, freed: out of the world the Keepers' to catch, as in the
    world - no move re-takes her), or no longer in the place it was planned from (moved meanwhile by another hand: the
    dark's moves, a put, a release)."""
    return _loose(sm) or _place_id(H, hive, m.get("id"), sm) != m.get("from")
''',
     '''def at_large(H, hive, nid, sm):
    """A captive loose out of the world - set down at a stand when her session was long over, let go when the power
    failed, freed and left behind.  In the world the Keepers' own eyes and legs bring her in; out of it no mind runs for
    them, and she lay where she was for good: a hive nobody watched ended with nearly all its women on its floors.  The
    clock seconds until the nearest living Keeper within the walls is with her (9.4's walk), or None: she is not loose,
    or in the world (his to catch there), or beyond the walls, or no Keeper is left."""
    if nid in H.s.npcs.active or not _loose(sm) or sm.get("state") == "capsule":
        return None
    index, within = H.s.npcs.index, getattr(H, "inside", None)
    at = _xyz(sm.get("pos"))
    if at is None or (callable(within) and not within(hive, at, 1.0)):
        return None
    d1, best = deck_at(hive, at), None
    for uid in H.units_of(hive, "keeper"):
        u = H.s.npcs.active.get(uid)
        p = _xyz(list(u.pos) if u is not None else (index.get(uid) or {}).get("pos"))
        if p is None or (callable(within) and not within(hive, p, 1.0)):
            continue
        d0 = deck_at(hive, p)
        if d0 == d1:
            t = _walk_s(p, at)
        else:                                       # (by the column his deck and hers are joined at)
            c0, c1 = _column(hive, d0), _column(hive, d1)
            t = _walk_s(p, c0) + DECK_S * abs(d1 - d0) + _walk_s(c1, at)
        if best is None or t < best:
            best = t
    return best


def _stale(H, hive, m, sm):
    """Is her pending move stale?  She is loose now (let go, freed: out of the world the Keepers' to catch, as in the
    world - no move re-takes her, but the one of the Keeper sent to fetch her: "walk"), or no longer in the place it was
    planned from (moved meanwhile by another hand: the dark's moves, a put, a release)."""
    return (_loose(sm) and m.get("walk") is None) or _place_id(H, hive, m.get("id"), sm) != m.get("from")
'''),
    ('''def move(H, hive, nid, to, why="", prio=1, fb=(), now=None, end_t=None):
''', '''def move(H, hive, nid, to, why="", prio=1, fb=(), now=None, end_t=None, walk=None):
'''),
    ('''    if _loose(sm):
        return "loose"
    old = pending(hive, nid)
''', '''    if _loose(sm) and walk is None:                 # (walk: fetch, below - a Keeper is on his way to her)
        return "loose"
    old = pending(hive, nid)
'''),
    ('''    frm, frm_id = _place_pos(H, hive, nid, sm)
    t = now
    out = []
''', '''    frm, frm_id = _place_pos(H, hive, nid, sm)
    t = now + max(0.0, _num(walk))
    out = []
'''),
    ('''    if end_t is not None and math.isfinite(_num(end_t, math.nan)):
        m["end_t"] = round(_num(end_t), 1)
    reserve(dev, slot, nid)
    lst.append(m)
    return m
''', '''    if end_t is not None and math.isfinite(_num(end_t, math.nan)):
        m["end_t"] = round(_num(end_t), 1)
    if walk is not None:
        m["walk"] = round(_num(walk), 1)
    reserve(dev, slot, nid)
    lst.append(m)
    return m


def fetch(H, hive, nid, to, why="", prio=1, fb=(), now=None, end_t=None):
    """`move` for a captive loose out of the world: the nearest Keeper's walk to her comes first (at_large), then the two
    of them walk to the place.  "loose" when nobody can fetch her."""
    walk = at_large(H, hive, nid, H.s.npcs.index.get(nid))
    if walk is None:
        return "loose"
    return move(H, hive, nid, to, why=why, prio=prio, fb=fb, now=now, end_t=end_t, walk=walk)
'''),
])

sub("sentient/hollow/cantor.py", [
    ('''        where, pen = held.get(nid), pens.get(nid)
        if where is None and pen is None:
            continue                                    # (loose, the gallery's, in the Maw's passage: not the allocator's)
        if sm.get("state") == "capsule":
            continue
        try:
            cands.append(_cand(H, hive, cs, plan, nid, sm, where, pen, now, roster_of, standing, standing_to))
''', '''        where, pen = held.get(nid), pens.get(nid)
        loose = where is None and pen is None
        if loose and BG.at_large(H, hive, nid, sm) is None:
            continue                                    # (loose in the world - its Keepers' to catch - or out of their
            #                                              reach, the gallery's, in the Maw's passage: not the allocator's)
        if sm.get("state") == "capsule":
            continue
        try:
            c = _cand(H, hive, cs, plan, nid, sm, where, pen, now, roster_of, standing, standing_to)
            if loose:                                   # (out of the world: a Keeper fetches her - background.fetch -, a
                c.update({"dev": None, "kind": None, "hall": None, "st": "done", "loose": True,     # finished one, to
                          "deck": max(1, int(BG.deck_at(hive, sm.get("pos")) or 1))})               # work or to rest)
            cands.append(c)
'''),
    ('''                got = BG.move(H, hive, nid, m.dest, why=m.why, prio=int(m.prio), fb=fb, now=now, end_t=m.end_t)
''', '''                take = BG.fetch if c.get("loose") else BG.move
                got = take(H, hive, nid, m.dest, why=m.why, prio=int(m.prio), fb=fb, now=now, end_t=m.end_t)
'''),
    ('''    """alloc's snapshot of a v2 hive at clock time now (alloc.py's docstring is the contract): the women it holds -
    in devices and pens, in the world and out of it, never a loose one, the gallery's or one in transit - the devices
''', '''    """alloc's snapshot of a v2 hive at clock time now (alloc.py's docstring is the contract): the women it holds -
    in devices and pens, in the world and out of it, those loose in its halls out of the world whom a Keeper can fetch
    (background.at_large), never one loose in the world, the gallery's or one in transit - the devices
'''),
])

sub("sentient/hollow/alloc.py", [
    ('''            out.append((2, nid, plan.rest_for(k), ask, c))
            continue
        if kd is None:
            continue
''', '''            out.append((2, nid, plan.rest_for(k), ask, c))
            continue
        if kd is None:
            if st == "done":                              # (loose out of the world, a Keeper sent for her: to holding)
                out.append((2, nid, plan.holding, "done", c))
            continue
'''),
])
