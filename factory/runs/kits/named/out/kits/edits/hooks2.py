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
    ('''    lst = []
    sp = fix = None
    for slot, nid in enumerate(dev.get("occ") or ()):
''', '''    lst, sp = [], None
    for slot, nid in enumerate(dev.get("occ") or ()):
'''),
    ('''        if fix is None:
            sp, fix = row(dev.get("kind")) or {}, True
        fn = sp.get("stop")
''', '''        if sp is None:
            sp = row(dev.get("kind")) or {}
        fn = sp.get("stop")
'''),
    ('''    if occ is None:
        occ = occ_of(H, dev)
    k = _kind(dev.get("kind"))
    g = _asked(''', '''    if occ is None:                                     # (as its last turn left it)
        occ = occ_of(H, dev, hive, _fin(dev.get("wt"), _clock(H)))
    k = _kind(dev.get("kind"))
    g = _asked('''),
    ('''        self.t0 = self.t = self.t1 - self.dtc
''', '''        self.t0 = self.t = self.t1 - self.dtc
        self.ends = {}                                 # device id -> [(her ETA, her session's end)]: _work_flows
        for eta, did, end in (beat if isinstance(beat, dict) else {}).get("ends") or ():
            self.ends.setdefault(did, []).append((eta, end))
'''),
    ('''    def occ_hours(self, dev_id, n_end):
''', '''    def _work_flows(self, dev_id):
        """dev's flows as its work counts them: a woman taken out of it within the window whose session was over before
        her Keeper came left off working at its end, not at her ETA (the beat's "ends": background._complete)."""
        fl, ends = self._flow_index().get(dev_id, ()), self.ends.get(dev_id)
        if not fl or not ends:
            return fl
        fl = list(fl)
        for eta, end in ends:
            i = next((i for i, (t, dx) in enumerate(fl) if dx < 0 and abs(t - eta) < 1e-3), None)
            if i is not None:
                fl[i] = (max(self.t0, min(eta, end)), -1)
        return fl

    def occ_hours(self, dev_id, n_end, fl=None):
'''),
    ('''        there (landings, turns, releases and dark-deck moves at their clock times)."""
        s = n_end * self.dtc
        for t, dx in self._flow_index().get(dev_id, ()):
''', '''        there (landings, turns, releases and dark-deck moves at their clock times).  fl: these flows instead (its work's:
        _work_flows)."""
        s = n_end * self.dtc
        for t, dx in self._flow_index().get(dev_id, ()) if fl is None else fl:
'''),
    ('''        if not idles:
            return self.occ_hours(dev_id, n_end)
        t0, t1 = self.t0, self.t1
        fl = self._flow_index().get(dev_id, ())
''', '''        fl = self._work_flows(dev_id)
        if not idles:
            return self.occ_hours(dev_id, n_end, fl)
        t0, t1 = self.t0, self.t1
'''),
    ('''        if mode == 0:
            return self.occ_hours(dev_id, n_end)
        fl = self._flow_index().get(dev_id)
''', '''        fl = self._work_flows(dev_id)
        if mode == 0:
            return self.occ_hours(dev_id, n_end, fl)
'''),
    ('''            q = _fin(r) * (n / n_end if n_end else 1.0) * win.occ_hours(dev["id"], n_end)
''', '''            q = _fin(r) * (n / n_end if n_end else 1.0) * win.occ_hours(dev["id"], n_end, win._work_flows(dev["id"]))
'''),
])

sub("sentient/hollow/background.py", [
    ('''    rec = {"t0": round(t0, 3), "land": [], "turns": True}
''', '''    rec = {"t0": round(t0, 3), "land": [], "ends": [], "turns": True}
'''),
    ('''        rec["land"] = list(last.get("land") or ())
''', '''        rec["land"] = list(last.get("land") or ())
        rec["ends"] = list(last.get("ends") or ())  # (the women it brought whose sessions were over before that)
'''),
    ('''    t_sw = _work_her(H, hive, d0, s0, nid, sm, eta) if d0 is not None else eta
    lst = hive.get("moves") or []
''', '''    t_sw = _work_her(H, hive, d0, s0, nid, sm, eta) if d0 is not None else eta
    end = _num((sm.get("taken") or {}).get("end_t"), None) if d0 is not None else None     # (her session's there)
    lst = hive.get("moves") or []
'''),
    ('''    rec.setdefault("land", []).append((round(min(now, t_sw), 3), d0.get("id") if d0 is not None else None, d2["id"],
                                       nid, bool(D.failing(H, nid))))
    return 1, 1
''', '''    rec.setdefault("land", []).append((round(min(now, t_sw), 3), d0.get("id") if d0 is not None else None, d2["id"],
                                       nid, bool(D.failing(H, nid))))
    if end is not None and end < min(now, t_sw):    # (over before her Keeper came: the ledger counts her work to it)
        rec.setdefault("ends", []).append((round(min(now, t_sw), 3), d0.get("id"), end))
    return 1, 1
'''),
])
