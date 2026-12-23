"""The end of the session she was taken from travels in the landing's own note (a sixth field) instead of a list beside it: WP-30's
landings between the beats carry it along by themselves.  argv[1]: the root."""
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


sub("sentient/hollow/background.py", [
    ('"land": [], "ends": [], "turns": True}', '"land": [], "turns": True}'),
    ('''        rec["ends"] = list(last.get("ends") or ())  # (the women it brought whose sessions were over before that)
''', ''),
    ('landed=0, land=[], ends=[])', 'landed=0, land=[])'),
    ('''                                       nid, bool(D.failing(H, nid))))
    if end is not None and end < min(now, t_sw):    # (over before her Keeper came: the ledger counts her work to it)
        rec.setdefault("ends", []).append((round(min(now, t_sw), 3), d0.get("id"), end))
    return 1, 1
''', '''                                       nid, bool(D.failing(H, nid)), end))      # (end: her session's there - over before
    return 1, 1                                     #  her Keeper came, the ledger counts her work up to it)
'''),
])
sub("sentient/hollow/economy.py", [
    ('''        self.ends = {}                                 # device id -> [(her ETA, her session's end)]: _work_flows
        for eta, did, end in (beat if isinstance(beat, dict) else {}).get("ends") or ():
            self.ends.setdefault(did, []).append((eta, end))
''', '''        self.ends = {}                                 # device id -> [(her ETA, her session's end)]: _work_flows
        for e in (beat if isinstance(beat, dict) else {}).get("land") or ():
            if len(e) > 5 and e[5] is not None and e[1]:
                self.ends.setdefault(e[1], []).append((_fin(e[0]), _fin(e[5])))
'''),
    ('''        her Keeper came left off working at its end, not at her ETA (the beat's "ends": background._complete)."""
''', '''        her Keeper came left off working at its end, not at her ETA (the landing's own note: background._complete)."""
'''),
])
print("ok", W)
