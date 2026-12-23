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


sub("sentient/hollow/background.py", [
    ('''    why = H.devices.put_record(nid, d2["id"], s2, by=hive.get("cantor"), how="keeper")
    if why is not None:
        return (1, 0) if''', '''    why = H.devices.put_record(nid, d2["id"], s2, by=hive.get("cantor"), how="keeper",
                               end_t=D.end_now(H, hive, d2, s2, sm.get("med"), min(now, t_sw), m.get("end_t")))
    if why is not None:                             # (her session's clock from her ETA, whatever the beat that lands her;
        #                                              never past the end she keeps from the place a stop took her out of)
        return (1, 0) if'''),
])

p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()


def t(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)


t('''    hive["cantor"] = "c0"
    if not hasattr(H, "inside"):''', '''    hive["cantor"] = "c0"
    if not hive.get("bounds"):                                  # (its walls, as the manager keeps them: the plan's extent)
        at_ = [d["a"] for d in hive["devices"].values()] + [c for p in hive.get("pens") or () for c in p.get("cells") or ()]
        hive["bounds"] = [min(a[0] for a in at_) - 6, min(a[2] for a in at_) - 6,
                          max(a[0] for a in at_) + 6, max(a[2] for a in at_) + 6]
    if not hasattr(H, "inside"):''')
t('''    HS.run(H, hive, m["eta"] - t0 - 20.0, dt=20.0)
    before = stage(H, "w0")
''', '''    left = m["eta"] - t0
    HS.run(H, hive, 40.0, dt=20.0)
    C.decide(H, hive, H.now(), False)
    m2 = BG.pending(hive, "w0") or {}
    check(m2.get("eta") == m["eta"] and m2.get("to") == m["to"], "loose: the next decisions leave him to it: the same "
          "place at the same time (%s at %+.0f s; %s at %+.0f s)" % (m.get("to"), _d(m.get("eta"), t0), m2.get("to"),
                                                                    _d(m2.get("eta"), t0)))
    HS.run(H, hive, left - 40.0 - 20.0, dt=20.0)
    before = stage(H, "w0")
''')
t('''    # nobody to send
    for what in''', '''    # she keeps the end of the session a stop cut short, whatever the beat that lands her
    H, hive, _ = world(0)
    keeper(H, hive)
    n = HS.woman(H, "w0", seed=3)
    HS.hold_out(H, hive, one(H, hive, "berth"), n)
    t0 = H.now()
    kept = {}
    for name, end in (("kept", t0 + 330.0), ("none", None)):
        m = BG.move(H, hive, "w0", one(H, hive, "loom" if name == "kept" else "frame")["id"], why="reassign:loom", now=H.now(),
                    end_t=end)
        eta = m["eta"]
        hive["eco"]["cantor_t"] = t0 + 1e6
        HS.run(H, hive, 120.0 * (1 + int((eta - H.now()) // 120.0)), dt=120.0)
        e = (H.s.npcs.index["w0"].get("taken") or {}).get("end_t")
        kept[name] = (e, eta, D.session_s(H, hive, one(H, hive, "loom" if name == "kept" else "frame"), 0, None))
        if name == "kept" and stage(H, "w0") != "held":
            break
    check(kept["kept"][0] == round(t0 + 330.0, 1), "loose: moved to go on with a session another place cut short, she keeps "
          "its end (%s, not %s)" % (kept["kept"][0], round(kept["kept"][1] + (kept["kept"][2] or 0), 1)))
    if "none" in kept:
        e, eta, cap = kept["none"]
        check(cap is None or abs(e - (eta + cap)) < 0.2, "loose: a new session's clock starts as she arrives (%s), not at the "
              "beat that lands her: its end %s, %s s on" % (eta, e, cap))

    # a woman whose session is over and whom a need took: the move under way stands, an exit rule of her place goes before it
    over = cand("a", seen=False, st="done", kind="organ", dev="d_organ", appt=True, appt_p=1.0, appt_to="d_loom")
    worn = cand("b", seen=False, st="done", kind="organ", dev="d_organ", appt=True, appt_p=1.0, appt_to="d_loom",
                med={"hoarse": 0.95})
    free = cand("c", seen=False, st="done", kind="organ", dev="d_organ")
    ex = {x[1]: (x[0], x[3]) for x in A.exits(snap([over, worn, free]), random.Random(1))}
    check("a" not in ex and ex.get("c") == (2, "done") and ex.get("b", (0, ""))[0] == 2,
          "loose: a finished woman already on her way to work is not turned round to rest by the next decision; one with no "
          "move goes to rest, and an exit rule of her place still goes before a move (%s)" % (ex,))

    # nobody to send
    for what in''')
t('''        if "beyond" in what:
            H.inside = lambda hv, pos, pad=0.0: abs(pos[0] - hv["x"]) <= 128 and abs(pos[2] - hv["z"]) <= 128
''', '')
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok tests")
