"""fetch5: a loose woman's fetch stands (no exit makes her move again), a finished woman on her way to work stays on it, a
move's session starts at its ETA and never outlives the end she keeps; the fixture's hive has its walls.  argv[1]: the root."""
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


sub("sentient/hollow/alloc.py", [
    ('''        if sp is not None and sp >= 2:
            continue                                      # (every other exit is prio 2: no roll drawn for her)
''', '''        if sp is not None and sp >= 2:
            continue                                      # (every other exit is prio 2: no roll drawn for her)
        leaving = sp is not None                          # (a move stands for her already: her session being over asks
        #                                                    for no other - a need's place she is on her way to is one)
'''),
    ('''        if kd is None:
            if st == "done":                              # (loose out of the world, a Keeper sent for her: to holding)
                out.append((2, nid, plan.holding, "done", c))
            continue
''', '''        if kd is None:
            if st == "done" and not leaving:              # (loose out of the world: a Keeper brings her to holding)
                out.append((2, nid, plan.holding, "done", c))
            continue
'''),
    ('''        if ask == "done" or st == "done":
            out.append((2, nid, _done_to(plan, kd), "done", c))
    out.sort(''', '''        if (ask == "done" or st == "done") and not leaving:
            out.append((2, nid, _done_to(plan, kd), "done", c))
    out.sort('''),
])
