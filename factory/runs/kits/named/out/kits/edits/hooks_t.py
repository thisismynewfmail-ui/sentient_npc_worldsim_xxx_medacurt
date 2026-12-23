W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-kits/"
p = W + "tests/test_hollow_ground.py"
s = open(p, encoding="utf-8").read()


def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)


sub('''  * loose      a woman set down at a stand out of the world: a Keeper fetches her, as in it - and only a Keeper;
''', '''  * loose      a woman set down at a stand out of the world: a Keeper fetches her, as in it - and only a Keeper;
  * hooks      a kind's own answers to the ledger (eco_units, eco_power, eco_reach): asked of a machine that runs, and
               a hook that breaks is said and counted, the row's rule standing in - never swallowed;
  * spent      a woman past one of her machine's own stops, or past her session's end, makes nothing more: one reading
               (economy.at_stop) for every kind, the same at every cadence;
''')

sub('''def _d(t, t0):
    return (t - t0) if isinstance(t, (int, float)) else float("nan")
''', '''def _d(t, t0):
    return (t - t0) if isinstance(t, (int, float)) else float("nan")


# ====================================================================== what the ledger counts as work
def bench(key, women=1, hooks=None, deck=3, secs=None, near=False, **row):
    """A hive with nothing but a power plant and one device of a throwaway kind holding `women` (out of the world, or in
    it): (H, hive, dev).  hooks: {name: fn or value} on its Kind; secs: the clock seconds left of every session."""
    f = dict(slots=max(1, women), deck=(deck,), shed=None, needs_power=False)
    f.update(row)
    HS.standin_kind("tk_plant", slots=0, holds=False, deck=(3,), shed=None, makes={"power": 2.0}, needs_power=False)
    HS.standin_kind(key, **f)
    ECO.forget()
    for name, v in (hooks or {}).items():
        setattr(type(D.KINDS[key]), name, v)
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=[])
    hive["size"], hive["doctrine"], hive["lumen"] = "small", "labor", 40
    HS.device(H, hive, "tk_plant", deck=3, i=90)
    dev = HS.device(H, hive, key, deck=deck, i=91, slots=f["slots"])
    for i in range(women):
        w = HS.woman(H, "b%d" % i, seed=70 + i)
        if near:
            HS.hold_in(H, hive, dev, w, i)
        else:
            assert HS.hold_out(H, hive, dev, w, i) is None
        if secs is not None:
            end = round(H.now() + secs, 1)
            H.s.npcs.index[w.id]["taken"]["end_t"] = end
            if near:
                w.d["ahold"]["end_t"] = end
    return H, hive, dev


def unbench(*keys):
    for k in keys + ("tk_plant",):
        HS.forget_kind(k)
    ECO.forget()


def said():
    c = errors.counts()
    return sum(c.values()) if isinstance(c, dict) else 0


def quiet(fn):
    """fn() with stderr kept: (what it returned, what it said)."""
    import contextlib
    import io
    buf = io.StringIO()
    with contextlib.redirect_stderr(buf), contextlib.redirect_stdout(buf):
        got = fn()
    return got, buf.getvalue()


@guarded
def hooks(seed=1):
    """A kind's own answers to the ledger: only of a machine that runs, and a broken one is heard."""
    held = lambda self, hive, dev, res, occ: float(len(occ))                                    # noqa: E731
    try:
        # goods: a kind that counts its women itself makes nothing while it is stopped, jammed or broken
        H, hive, dev = bench("tk_salter", 2, hooks={"eco_units": held}, makes={"salt": 1.0}, st={"on": True})
        runs = ECO.made(H, hive, dev, "salt", 1.0)
        dev["st"]["on"] = False
        off = ECO.made(H, hive, dev, "salt", 1.0)
        dev["st"].update(on=True, jam=True)
        jam = ECO.made(H, hive, dev, "salt", 1.0)
        dev["st"]["jam"] = False
        type(D.KINDS["tk_salter"]).eco_idle = True
        dev["st"]["on"] = False
        own = ECO.made(H, hive, dev, "salt", 1.0)
        check(runs > 0 and off == 0.0 and jam == 0.0 and own == runs,
              "hooks: a kind that answers eco_units with its women: %.2f of salt an hour running, %.2f stopped, %.2f jammed; "
              "a kind that says it answers for the machine at rest too (eco_idle) is asked: %.2f" % (runs, off, jam, own))
        type(D.KINDS["tk_salter"]).eco_idle = False
        dev["st"]["on"] = True

        # ... and what breaks inside it is said and counted, the row's rule standing in
        def broken(self, *a):
            raise ValueError("a kind's own arithmetic")
        type(D.KINDS["tk_salter"]).eco_units = broken
        n0 = said()
        v, text = quiet(lambda: [ECO.made(H, hive, dev, "salt", 1.0) for _ in range(5)])
        n1 = said()
        del type(D.KINDS["tk_salter"]).eco_units
        row_ = ECO.made(H, hive, dev, "salt", 1.0)
        check(n1 - n0 == 5 and len(set(v)) == 1 and v[0] == row_ > 0 and text.count("tk_salter.eco_units") == 1,
              "hooks: an eco_units that raises: the row's rule stands in (%.2f an hour, the row's own %.2f), the fault named "
              "once and counted every time (%d of 5; %r)" % (v[0], row_, n1 - n0, text.strip().splitlines()[:1]))
        unbench("tk_salter")

        # power: the same two rules for a maker of power
        watts = lambda self, hive, dev, occ: 0.4 * len(occ)                                      # noqa: E731
        H, hive, dev = bench("tk_strides", 2, hooks={"eco_power": watts}, makes={"power": 0.3}, st={"on": True})
        g = ECO.power_of(H, hive, dev)
        dev["st"]["on"] = False
        g_off = ECO.power_of(H, hive, dev)
        dev["st"]["on"] = True
        type(D.KINDS["tk_strides"]).eco_power = broken
        n0 = said()
        g_br, text = quiet(lambda: ECO.power_of(H, hive, dev))
        n1 = said()
        del type(D.KINDS["tk_strides"]).eco_power
        g_row = ECO.power_of(H, hive, dev)
        check(abs(g - 0.8) < 1e-9 and g_off == 0.0 and n1 - n0 == 1 and g_br == g_row > 0 and "tk_strides.eco_power" in text,
              "hooks: eco_power: %.2f pu running, %.2f stopped; raising, the row's %.2f stands in (%.2f) and the fault is "
              "said and counted (%d)" % (g, g_off, g_row, g_br, n1 - n0))
        unbench("tk_strides")

        # calm: the decks a kind reaches - junk and exceptions alike
        H, hive, dev = bench("tk_hum", 1, hooks={"eco_reach": lambda self, hive, dev: [1, 2]}, deck=2,
                             makes={"calm": 0.5}, st={"on": True})

        def calm():
            hive["eco"]["line"]["calm"] = [0.0, 0.0, 0.0]
            H.s.clock.t += 20.0
            ECO.settle(H, hive, 20.0, H.now())
            return [round(x, 4) for x in hive["eco"]["line"]["calm"]]
        a = calm()
        type(D.KINDS["tk_hum"]).eco_reach = broken
        n0 = said()
        b, text = quiet(calm)
        n1 = said()
        del type(D.KINDS["tk_hum"]).eco_reach
        c = calm()
        check(a[0] > 0 and a[1] > 0 and a[2] == 0.0 and b[0] == b[2] == 0.0 and b[1] == c[1] > 0 and n1 > n0
              and "tk_hum.eco_reach" in text,
              "hooks: eco_reach: calm on the decks it names %s; raising, on its own deck alone %s (as a kind without it: %s), "
              "said and counted (%d)" % (a, b, c, n1 - n0))
    finally:
        unbench("tk_salter", "tk_strides", "tk_hum")


@guarded
def spent(seed=1):
    """A woman past her machine's own stop, or past her session's end, is no worker any more."""
    stops = ((("med.strain", ">=", 0.8),), (("body.energy", "<", 0.3),))
    try:
        # out of the world: her strain is known there, her tiredness is not (nobody sees it)
        H, hive, dev = bench("tk_loomy", 3, makes={"salt": 1.0, "calm": 0.2}, stops=stops, st={"on": True})
        idx = H.s.npcs.index
        full = ECO.made(H, hive, dev, "salt", 1.0)
        idx["b1"]["med"] = dict(idx["b1"].get("med") or {}, strain=0.9)
        two = ECO.made(H, hive, dev, "salt", 1.0)
        got = [ECO.at_stop(H, hive, dev, w) for w in ("b0", "b1", idx["b1"], "b2", None, "nobody")]
        check(full > 0 and abs(two - full * 2.0 / 3.0) < 1e-9 and got == [False, True, True, False, False, False],
              "spent: three women, one past the row's own stop (strain): %.3f of salt an hour, then %.3f; at_stop says so of "
              "her alone, by her id or her index entry (%s)" % (full, two, got))
        for w in ("b0", "b2"):
            idx[w]["med"] = dict(idx[w].get("med") or {}, strain=0.9)
        none = ECO.made(H, hive, dev, "salt", 1.0)
        check(none == 0.0, "spent: all three past it: %.3f (the machine waits for its next women)" % none)
        unbench("tk_loomy")

        # in the world: what her body shows counts too
        H, hive, dev = bench("tk_loomy", 2, near=True, makes={"salt": 1.0}, stops=stops, st={"on": True})
        n = H.s.npcs.active["b0"]
        full = ECO.made(H, hive, dev, "salt", 1.0)
        n.body.energy = 0.2
        half = ECO.made(H, hive, dev, "salt", 1.0)
        check(full > 0 and abs(half - full / 2.0) < 1e-9 and ECO.at_stop(H, hive, dev, n) and ECO.at_stop(H, hive, dev, "b0")
              and not ECO.at_stop(H, hive, dev, "b1"),
              "spent: in the world a woman worn out past the row's stop (her energy) makes nothing: %.3f, then %.3f; at_stop "
              "takes her NPC as well" % (full, half))
        unbench("tk_loomy")

        # a maker of power
        H, hive, dev = bench("tk_strides", 2, makes={"power": 0.3}, stops=stops, st={"on": True})
        g = ECO.power_of(H, hive, dev)
        H.s.npcs.index["b0"]["med"] = dict(H.s.npcs.index["b0"].get("med") or {}, strain=0.85)
        g1 = ECO.power_of(H, hive, dev)
        check(g > 0 and abs(g1 - g / 2.0) < 1e-9, "spent: two at a maker of power, one past its stop: %.3f pu, then %.3f" % (g, g1))
        unbench("tk_strides")

        # her session over: nothing more is done to her and nothing more is made of her
        H, hive, dev = bench("tk_loomy", 1, secs=30.0, makes={"salt": 1.0}, st={"on": True})
        rate_ = ECO.made(H, hive, dev, "salt", 1.0)
        t0 = H.now()
        H.s.clock.t = t0 + 40.0
        dev["wt"] = round(H.now(), 3)
        last = ECO.made(H, hive, dev, "salt", 40.0 / GH)
        H.s.clock.t = t0 + 60.0
        dev["wt"] = round(H.now(), 3)
        after = ECO.made(H, hive, dev, "salt", 20.0 / GH)
        check(rate_ > 0 and abs(last - rate_ * 30.0 / GH) < 1e-6 and after == 0.0,
              "spent: her session ends 30 s into a turn of 40 s: %.4f (30 s of it: %.4f), and %.4f in the next turn while she "
              "waits for her Keeper" % (last, rate_ * 30.0 / GH, after))
        unbench("tk_loomy")

        # the same at every cadence: a line's make and a stock's, her session over 70 s in; her Keeper there 200 s in or never
        for res in ("charge", "sap", "salt"):
            for fetched in (False, True):
                out = {}
                for dt in (1.0, 20.0, 120.0):
                    H, hive, dev = bench("tk_loomy", 2, makes={res: 0.5}, st={"on": True},
                                         hooks={"work": _bank(res)} if res == "salt" else None)
                    HS.standin_kind("tk_seat", slots=1, deck=(1,), shed=None, needs_power=False)
                    seat = HS.device(H, hive, "tk_seat", deck=1, i=95, slots=1)
                    t0 = H.now()
                    H.s.npcs.index["b0"]["taken"]["end_t"] = round(t0 + 70.0, 1)
                    for k_ in ("charge",):
                        hive["eco"]["line"][k_] = 0.0
                    hive["eco"]["cantor_t"] = t0 + 1e6
                    if fetched:
                        from sentient.hollow import background as BG
                        m = BG.move(H, hive, "b0", seat["id"], why="done", now=t0)
                        m["eta"] = round(t0 + 200.0, 1)
                    m0 = hive["eco"]["stats"]["made"].get(res, 0.0)
                    HS.run(H, hive, 240.0, dt=dt)
                    out[dt] = round(hive["eco"]["stats"]["made"].get(res, 0.0) - m0, 4)
                    if fetched and (dev["occ"][0] is not None or seat["occ"][0] != "b0"):
                        out[dt] = "she never came to the seat"
                    unbench("tk_loomy", "tk_seat")
                per = 0.5 * (240.0 + 70.0) / GH
                ok = all(isinstance(v, float) for v in out.values()) and max(out.values()) - min(out.values()) <= 2e-3
                check(ok and abs(out[1.0] / per - 1.0) <= 0.05,
                      "spent: two women at a maker of %s over 240 s, one session over after 70 s%s: %s at beats of 1, 20 and "
                      "120 s (310 s of work: %.3f)" % (res, ", her Keeper there after 200 s" if fetched else "", out, per))
    finally:
        unbench("tk_loomy", "tk_strides", "tk_seat")

    # no slower: the ledger's reading of forty women, with stops and without
    try:
        H, hive, dev = bench("tk_loomy", 40, makes={"salt": 1.0}, stops=stops, st={"on": True}, slots=40)
        row_ = ECO.row("tk_loomy")
        fn, t = row_["stop"], {}
        for name, f in (("with", fn), ("without", None), ("with ", fn), ("without ", None)):
            row_["stop"] = f
            best = 1e9
            for _ in range(60):
                a = time.perf_counter()
                ECO.occupancy(H, hive)
                best = min(best, time.perf_counter() - a)
            t[name.strip()] = min(best, t.get(name.strip(), 1e9))
        row_["stop"] = fn
        check(t["with"] - t["without"] < 0.4e-3, "spent: forty women read by the ledger in %.3f ms with the row's stops, "
              "%.3f ms without" % (t["with"] * 1e3, t["without"] * 1e3))
    finally:
        unbench("tk_loomy")


def _bank(res):
    """A Kind.work that banks what made() says for the step - as the stock-making kinds do."""
    def work(self, H, hive, dev, dtc, now):
        q = ECO.made(H, hive, dev, res, dtc / GH)
        if q > 0:
            ECO.put(H, hive, dev, res, q)
        return False
    return work
''')
sub('''UNIT = (usable, jam_mask, unseen, locks, chosen, loose)
''', '''UNIT = (usable, jam_mask, unseen, locks, chosen, loose, hooks, spent)
''')
compile(s, p, "exec")
open(p, "w", encoding="utf-8").write(s)
print("ok")
