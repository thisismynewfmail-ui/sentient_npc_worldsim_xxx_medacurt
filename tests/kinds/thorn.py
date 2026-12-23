"""Fever Thorn (WP-D4.3): the fever and its end on every way out (F-B, audit D2), the course (three doses, three days apart), the
press at the peak and its serum, dry air (audit B2), and what a player can do about each."""
from sentient.hollow import dev_thorn as TH
from sentient.hollow import economy as ECO
from sentient.hollow import panel_math as PM

GH, DAY = 50.0, 1200.0


def _lucky(bed, her, react=False, miss=False):
    """The two dice of the coming dose, laid as a cause would lay them (the count of doses seeds them)."""
    v = bed.dev["proc"]["s"][0]
    v["lk"] = [0.0 if miss else 0.99, 0.0 if react else 0.99]


def _primed(bed, her, days=3.0, n=2):
    """A woman at her peak: n doses, the last `days` ago, and a fresh visit."""
    now = bed.now
    ts = [round(now - (days + 3.0 * (n - 1 - i)) * DAY, 1) for i in range(n)]
    her.med["dose"] = {"n": n, "t": ts[-1], "ts": ts, "peak": round(ts[-1] + (5.0 if n == 1 else 3.0) * DAY, 1)}
    her.med["titre"] = TH.titre_of(her.med["dose"], now)
    her.med.pop("draw_t", None)
    dev = bed.dev
    dev["proc"]["s"] = [dict(TH.NOBODY)]
    TH.Thorn.on_enter(bed.k, bed.H, bed.hive, dev, 0, her.n, her.ah, now) if her.n is not None else None
    bed.D.new_session(bed.hive, dev, 0, her.med)


def _reach_press(bed, her, t):
    if t < 1:
        _primed(bed, her)


def _reach_back(bed, her, t):
    """The press's last minute: the stroke drawn, the bole full of what is hers, the roots about to give it back."""
    if t < 1:
        _primed(bed, her)
        v = bed.k.visit(bed.dev, her.nid, her.med, bed.now)
        v.update(ln=1, q=TH.LINE_H, pml=20.0, rt=0)
    elif t >= 6:
        v = bed.dev["proc"]["s"][0]
        if v["mode"] == "press" and not v["rt"]:
            v.update(q=TH.LINE_H + TH.STROKE_H)


def _reach_line(bed, her, t):
    if t < 1:
        _primed(bed, her)
        bed.k.visit(bed.dev, her.nid, her.med, bed.now).update(ln=1, q=TH.LINE_H, pml=20.0)


def _reach_dry(bed, her, t):
    """The line still in her arm, and all but the last drops of the glass hers again."""
    if t < 1:
        _primed(bed, her)
    bed.k.visit(bed.dev, her.nid, her.med, bed.now).update(ln=1, q=TH.LINE_H, pml=0.5, rt=0)


def _reach_reaction(bed, her, t):
    _lucky(bed, her, react=True)


def _reach_miss(bed, her, t):
    _lucky(bed, her, miss=True)
    her.pin(flinch=1.0)


def _reach_flood(bed, her, t):
    if t < 1:
        _primed(bed, her)


REACH = {"press": _reach_press, "return": _reach_back, "reaction": _reach_reaction, "miss": _reach_miss,
         "verb:ret": _reach_line, "verb:withdraw": _reach_dry, "verb:flood": _reach_flood,
         "verb:vials": lambda bed, her, t: bed.tray("serum", 3.0) if t < 1 else None,
         "verb:gall": lambda bed, her, t: None,
         "hollow_flask": lambda bed, her, t: bed.do("elute") if t > 1 and bed.dev["proc"].get("load", 0) >= 0.05 else
         bed.dev["proc"].__setitem__("load", 1.0)}


def _fever(ctx):
    """One dose, watched to its end: the numbers a doctor would chart."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _lucky(bed, her)
    top, at38, over = 37.0, None, None
    ch0, water0 = bed.dev["proc"]["ch"], bed.used("water")
    for i in range(300):
        bed.run(1.0)
        t = her.body.temp
        if t > top:
            top = t
        if at38 is None and t >= 38.0:
            at38 = i / GH
        if at38 is not None and over is None and t < 37.1:
            over = i / GH
    d = her.med["dose"]
    ctx.check(d["n"] == 1 and abs(d["peak"] - d["t"] - 120 * GH) < 1, "one dose, her titre due to peak five days on")
    ctx.check(38.2 <= top <= 38.5, "the fever tops out at %.2f C (38.2 to 38.5)" % top)
    ctx.check(at38 is not None and over is not None and over < 6.0, "38.0 at %s h, over by %s h: inside the visit" % (at38, over))
    ctx.check(bed.dev["proc"]["ch"] == ch0 - 1, "a dose is one charge")
    ctx.check("water" not in (ctx.field("eats") or {}) and "mist" not in ctx.source().lower(), "the leaves fan dry air: no water eaten, no mist")
    ctx.check(water0 is not None, "the cisterns are read")
    seen = {w for _, _, w in bed.events}
    ctx.check({"branch", "dose", "fever", "ease"} <= seen, "her mind is told of the boughs, the prick, the fever and its ease (%s)" % sorted(seen))
    ctx.check(her.ah.get("fin") == "primed", "she leaves primed")
    end = her.ah["end_t"]
    ctx.near("a dose visit is six game hours", (end - her.ah["t"]) / GH, 6.0, tol=0.05)


def _hard(ctx):
    """The worst the numbers can do: no power for the leaves; and a woman who meddles with nothing."""
    v = dict(TH.NOBODY, mode="dose", w=TH.SEAT_S + TH.DOWN_S, td=0.0, lag=TH.ONSET_H, py=TH.CLIMB_H, pk=0.0)
    TH.advance(v, 6.0, {"run": False, "bough": False}, 0.0, 1.0, 0.0)
    ctx.check(37.0 + v["pk"] <= 38.5, "in the dark, the tree stopped, a fever still tops out at %.2f C" % (37.0 + v["pk"]))
    ctx.check(v["f"] == 0.0, "and is over in the visit")
    a = dict(TH.NOBODY, mode="dose", w=TH.SEAT_S + TH.DOWN_S, td=0.0, lag=TH.ONSET_H, py=TH.CLIMB_H, pk=0.0)
    base = dict(a)
    worse = 0
    g = {"run": True, "bough": True}
    for start in (0.5, 1.5, 2.6, 3.3, 3.6, 4.2):
        for what, amount in (("air", TH.AIR_C), ("sap", TH.GALL_SAP)):
            x, y = dict(base), dict(base)
            TH.advance(x, start, g, 1.0, 1.0, 0.0)
            TH.advance(y, start, g, 1.0, 1.0, 0.0)
            y[what] += amount
            for _ in range(120):
                TH.advance(x, 0.05, g, 1.0, 1.0, 0.0)
                TH.advance(y, 0.05, g, 1.0, 1.0, 0.0)
                worse += y["f"] > x["f"] + 1e-6
    ctx.check(worse == 0, "air and galls, whenever given, never leave her warmer later (%d of 1440 moments did)" % worse)


def _ways(ctx):
    """F-B: let out at the fever's height, by every way there is: never past 38.5, back under 37.5 within two hours."""
    bad, tried = [], 0
    for way in ctx.WAYS if hasattr(ctx, "WAYS") else ("freed", "rescued", "transfer", "dark", "broken", "floor", "bound", "record", "panel"):
        bed = ctx.bed(others=("cradle", "vine", "berth"), mind=False)
        her = bed.put("rested")
        _lucky(bed, her)
        bed.run(175.0)
        hot = her.body.temp
        if way == "record":
            bed.leave(her)
        try:
            bed.let_out(her, way)
        except Exception as e:
            bad.append("%s: %s" % (way, e))
            continue
        tried += 1
        if her.n is None:
            bed.come(her)
        top = her.body.temp
        for _ in range(100):
            bed.run(1.0)
            if her.ah is None:                          # (free: her own body, a warm hall)
                her.body.tick(1.0, {"temp_c": 18.0, "warmth": 0.8, "exertion": 0.03})
            top = max(top, her.body.temp)
        if hot < 37.9 or top > 38.5 or her.body.temp >= 37.5:
            bad.append("%s: %.2f, then %.2f, %.2f" % (way, hot, top, her.body.temp))
        if (bed.dev["proc"]["s"][0].get("nid")) and bed.dev["occ"][0] is None:
            bad.append("%s: the tree still thinks it has her" % way)
    ctx.check(not bad and tried >= 8, "let out at the height by %d ways: cool within two hours, never past 38.5 %s" % (tried, bad))


def _course(ctx):
    rule = ctx.field("entry")
    from sentient.hollow import kindspec as KS
    now = 40 * DAY

    def lets(n, h, **med):
        ts = [now - h * GH]
        m = dict({"dose": {"n": n, "t": ts[0], "ts": ts}, "plasma": 0.0}, **med)
        return KS.test(rule, KS.context(med=m, now=now))
    ctx.check(KS.test(rule, KS.context(med={}, now=now)), "a woman never dosed may sit")
    ctx.check(not lets(1, 71.0) and lets(1, 73.0) and not lets(3, 100.0), "71 h after a dose no, 73 h yes, a fourth dose never")
    ctx.check(lets(3, 72.0, titre=0.9) and not lets(3, 72.0, titre=0.9, draw_t=now - 20 * GH), "the press at the peak, never within a day of a draw")
    ctx.check(not KS.test(rule, KS.context(med={"dose": {"bar": True}}, now=now)) and not lets(1, 73.0, plasma=0.25), "never barred, never short of plasma")
    for h in (30, 71):
        ctx.check(TH.visit_of({"dose": {"n": 1, "t": now - h * GH, "ts": [now - h * GH], "peak": now + 200 * GH}}, now) == "rest",
                  "%d h after a dose the tree lets her be" % h)
    d = {"n": 2, "ts": [0.0, 3 * DAY], "t": 3 * DAY, "peak": 6 * DAY}
    ctx.near("titre at the booster's peak is panel_math's", TH.titre_of(d, 6 * DAY), PM.thorn_titre([0.0, 3 * DAY], 6 * DAY), rel=1e-3)


def _press(ctx):
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _primed(bed, her)
    ti, p0 = her.med["titre"], her.med.get("plasma", 0.0)
    sent = bed.stock("serum") + bed.tray("serum")
    ctx.near("a press is three game hours", (her.ah["end_t"] - bed.now) / GH, 3.0, tol=0.05)
    seen_press, held = False, 0.0
    for _ in range(149):
        bed.run(1.0)
        seen_press |= bool(bed.dev["st"]["press"])
        held = max(held, bed.dev["proc"]["s"][0]["pml"])
    made = bed.dev["proc"]["load"]
    ctx.check(seen_press and 55 <= held <= 60, "the bole held %.0f ml at a time, never more than 60" % held)
    ctx.near("serum: three doses times her titre (%.2f)" % ti, made, 3.0 * ti, rel=0.02)
    ctx.near("plasma kept: 0.04 a game hour of the stroke", her.med["plasma"] - p0, 0.04 * TH.STROKE_H, rel=0.03)
    ctx.check(her.ah["fin"] == "pressed" and her.med["dose"]["press"] and her.med["draw_t"], "stamped: pressed, and the day's draw taken")
    ctx.check(her.med["titre"] < 0.4 * ti, "most of what she had learned went with it (%.2f)" % her.med["titre"])
    ctx.check(her.body.temp < 37.3, "a press brings no fever")
    bed.dev["proc"]["load"] = made
    ctx.check(bed.do("elute"), "a Wright taps the bole")
    ctx.near("and all of it is in the rack", bed.stock("serum") + bed.tray("serum") - sent, made, rel=0.01)
    ctx.check(bed.dev["st"]["vi"] == int(made) and bed.fx("hollow_flask"), "the wheel shows %d vials, and glints" % int(made))
    # slower, by the player's dial
    slow = ctx.bed(mind=False)
    h2 = slow.put("rested")
    _primed(slow, h2)
    pan = slow.panel(0, "machine")
    pan.act("dial", None, ["flow", 0.4])
    slow.dev.setdefault("p", {})["flow"] = 0.4
    slow.run(149.0)
    ctx.near("at 0.4 it takes four tenths of her", h2.med["plasma"], 0.04 * TH.STROKE_H * 0.4, rel=0.05)
    ctx.near("and makes four tenths", slow.dev["proc"]["load"], 3.0 * ti * 0.4, rel=0.05)


def _hands(ctx):
    """What a player can do, each to its end."""
    bed = ctx.bed()
    her = bed.put("rested")
    _lucky(bed, her)
    r = bed.act("skip", 0)
    bed.run(60.0)
    ctx.check(r.ok and not her.med["dose"].get("n") and her.body.temp < 37.4, "skipped in time, no thorn comes (%s)" % r)
    ctx.check(her.ah is None, "and she is not kept for nothing: the tree let her go within the hour")
    bed = ctx.bed()
    her = bed.put("rested")
    _lucky(bed, her)
    a = bed.act("latch"), bed.act("pin")
    bed.run(40.0)
    ctx.check(all(a) and not (her.med.get("dose") or {}).get("n"), "a latched bough reaches nobody (%s)" % (a,))
    bed.effect("jam")
    bed.dev["proc"]["bd"] = 1
    bed.run(2.0)
    ctx.check(bed.dev["st"]["bind"] == 3 and bed.do("unjam") and bed.dev["st"]["bind"] == 0 and ECO.running(bed.dev), "a Wright undoes the binding, and only a Wright")
    bed = ctx.bed()
    her = bed.put("rested")
    _primed(bed, her)
    bed.run(60.0)
    load = bed.dev["proc"]["load"]
    r = bed.act("flood")
    bed.run(5.0)
    p = her.med["plasma"]
    ctx.check(load > 0.3 and r.ok and bed.dev["proc"]["load"] < 0.01, "flooded: %.2f doses down the drain" % load)
    ctx.check(bed.release(her) and bed.dev["occ"][0] is None, "returned, withdrawn, unbound: she is out")
    ctx.check(her.med["plasma"] <= p - 0.02, "with what stood in the glass inside her again")
    ctx.check(bed.dev["proc"]["s"][0]["nid"] is None and bed.dev["st"]["press"] == 0, "and the tree has forgotten her")


def _far(ctx):
    """Watched or not, one life: 300 steps of a second, or one step."""
    out = []
    for steps in (1, 7, 300):
        bed = ctx.bed(mind=False)
        her = bed.put("rested", out=True)
        bed.far(300.0, steps)
        v = bed.dev["proc"]["s"][0]
        out.append((round(her.med.get("titre", 0.0), 4), her.med["dose"]["n"], round(her.med["dose"]["t"], 0), round(v["f"], 4), v["fin"], bed.dev["st"]["dose"]))
    ctx.check(all(abs(a - b) <= 0.01 if isinstance(a, float) else a == b for o in out[1:] for a, b in zip(o, out[0])),
              "one step of six hours is 300 of a second (%s)" % (out,))


def _last(ctx):
    """One town dust is four doses, the last of them too: in the world, a second at a time, and out of it by any step."""
    bed = ctx.bed(mind=False)
    bed.dev["proc"]["ch"], got = 4, []
    for _ in range(4):
        her = bed.put("rested")
        _lucky(bed, her)
        bed.run(90.0)
        got.append(int((her.med.get("dose") or {}).get("n", 0)))
        bed.let_out(her, "freed")
    ctx.check(got == [1, 1, 1, 1] and bed.dev["proc"]["ch"] == 0, "four charges are four doses, the last one too (%s)" % got)
    out = []
    for steps in (1, 7, 300):
        bed = ctx.bed(mind=False)
        bed.dev["proc"]["ch"] = 1
        her = bed.put("rested", out=True)
        bed.far(300.0, steps)
        out.append((her.med.get("dose") or {}).get("n"))
    ctx.check(out == [1, 1, 1], "the last charge lands near and far alike (%s)" % out)


def _boughs(ctx):
    """What the tile says of the boughs is what they do: down only while a dose is on its way, home when it is stopped."""
    def at(act, wait=39.0):
        bed = ctx.bed(mind=False)
        bed.dev["proc"]["ch"] = 1
        her = bed.put("rested")
        _lucky(bed, her)
        bed.run(wait)
        was = bed.dev["st"]["bough"], bed.dev["st"]["ch"]
        ok = act(bed, her)
        now = bed.dev["st"]["bough"]
        bed.run(14.0)
        return bed, her, was, bool(ok), now
    bed, her, was, _, _ = at(lambda b, h: True)
    ctx.check(was == (1, 1) and bed.dev["st"]["bough"] == 2 and bed.dev["st"]["ch"] == 0 and bed.dev["st"]["dose"] == 1,
              "coming down with the last drop (%s), then tapped, and the glass is empty" % (was,))
    for name, act, left in (("skip", lambda b, h: b.act("skip", 0), 1), ("latch", lambda b, h: b.act("latch"), 1),
                            ("drain", lambda b, h: b.act("drain"), 0)):
        bed, her, was, ok, now = at(act)
        st = bed.dev["st"]
        ctx.check(ok and was[0] == 1 and now == 0 and st["bough"] == 0 and st["dose"] == 0 and st["ch"] == left
                  and not (her.med.get("dose") or {}).get("n"), "%s on their way down: the boughs go home, nobody is dosed, %d charge left (%s)" % (name, left, st))
    bed.do("refill")
    bed.run(40.0)
    ctx.check((her.med.get("dose") or {}).get("n") == 1 and bed.dev["proc"]["ch"] == 3, "drained and refilled, they come again, with a new charge")
    bed, her, was, ok, now = at(lambda b, h: b.act("latch"))
    bed.do("unjam")
    bed.run(14.0)
    ctx.check((her.med.get("dose") or {}).get("n") == 1 and bed.dev["proc"]["ch"] == 0, "let go of again, the same drop comes down")
    bed, her, was, ok, now = at(lambda b, h: b.let_out(h, "freed") or True)
    ctx.check(bed.dev["proc"]["ch"] == 1, "a woman let up from under them leaves the drop in the thorn")

    def miss(b, h):
        _lucky(b, h, miss=True)
        h.pin(flinch=1.0)
        return True
    bed, her, was, ok, now = at(miss, 36.0)
    ctx.check(bed.dev["st"]["bough"] == 3 and bed.dev["st"]["dose"] == 0 and bed.dev["st"]["ch"] == 0, "a miss is shown as a miss, and its drop is gone (%s)" % bed.dev["st"])
    got = []
    bed = ctx.bed(mind=False)
    for v in ("latch", "pin"):
        bed.act(v)
        got.append(bed.dev["st"]["bind"])
    ctx.check(got == [1, 2], "each step of the binding is on the tile (%s)" % got)


def _again(ctx):
    """Dose, press, booster, press: the second press leaves her a third of what she had, like the first."""
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _primed(bed, her)
    now = bed.now
    d = her.med["dose"]
    d.update(k=TH.LEFT, kt=d["ts"][-1])                 # (as the booster leaves it after a first press)
    v = bed.dev["proc"]["s"][0]
    v["k0"] = TH.left_of(d, now)
    ti = TH.titre_of(d, now)
    ctx.near("three days after the booster her titre is whole again", ti, PM.thorn_titre(d["ts"], now), rel=1e-3)
    bed.run(149.0)
    ctx.near("and a second press leaves %.2f of it" % TH.LEFT, her.med["titre"], TH.LEFT * ti, rel=0.03)
    d = {"n": 2, "ts": [now - 3 * DAY, now - 1.5 * DAY], "k": 0.4, "kt": now - 1.5 * DAY, "peak": now}
    v = bed.k.visit({"id": "x", "proc": {}}, "nobody", {"dose": d}, now)
    ctx.near("half grown back is what a press begins from", v["k0"], 0.7, tol=1e-6)


def _skipped(ctx):
    """The gate and the visit agree on every record a player's skip can leave: nobody is called for nothing, no peak is lost."""
    from sentient.hollow import kindspec as KS
    rule, bed = ctx.field("entry"), ctx.bed(mind=False)
    her = bed.woman("rested")
    base, n_, idle, lost, early = bed.now, 0, [], [], []
    k = bed.k

    class H:
        """The clock and the two records the course's keeper reads."""
        s = bed.H.s
        t = base

        @classmethod
        def now(cls):
            return cls.t

        @staticmethod
        def captives_of(hive):
            return [her.nid]
    for n in (1, 2):
        for at_h in range(48, 200, 7):                  # (skipped so long after her last dose)
            ts = [base - 3 * DAY * (n - 1 - i) for i in range(n)]
            d = {"n": n, "t": ts[-1], "ts": ts, "peak": ts[-1] + (5 if n == 1 else 3) * DAY, "sk": base + at_h * GH}
            med = her.med
            med.clear()
            med.update(dose=d, plasma=0.0)
            TH.gate_clock(d, base + at_h * GH)
            for h in range(at_h, at_h + 100):
                H.t = base + h * GH
                k.keep(H, bed.hive, bed.dev, H.t)       # (the tree goes round once a game hour)
                med["titre"] = TH.titre_of(med["dose"], H.t)
                for half in (0.0, 0.5):
                    t = H.t + half * GH
                    lets, what = KS.test(rule, KS.context(med=med, now=t)), TH.visit_of(med, t)
                    n_ += 1
                    if lets and what == "rest":
                        idle.append((n, at_h, h + half))
                    if abs(t - med["dose"]["peak"]) <= 11.0 * GH and not lets:
                        lost.append((n, at_h, h + half))
                    if what == "dose" and t - (base + at_h * GH) < 71.9 * GH:
                        early.append((n, at_h, h + half))
    ctx.check(not idle and not lost and not early, "after a skip the peak still calls her and nothing else does for three days, over %d moments "
              "(for nothing %s, lost %s, early %s)" % (n_, idle[:3], lost[:3], early[:3]))
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    now = bed.now
    ts = [now - 100 * GH]
    her.med["dose"] = {"n": 1, "t": ts[0], "ts": ts, "peak": ts[0] + 5 * DAY}
    bed.dev["proc"]["s"] = [dict(TH.NOBODY)]
    TH.Thorn.on_enter(bed.k, bed.H, bed.hive, bed.dev, 0, her.n, her.ah, now)
    r = bed.act("skip", 0)
    d = her.med["dose"]
    ctx.check(r.ok and d["ts"] == ts and d["peak"] == ts[0] + 5 * DAY and not KS.test(rule, KS.context(med=her.med, now=bed.now)),
              "a skip keeps her last dose and her peak as they were, and shuts the gate (%s)" % d)


def _breath(ctx):
    """The player's air is spent whatever the tree is doing; and a failing woman's fever only falls."""
    for what in ("press", "wait"):
        bed = ctx.bed(mind=False)
        her = bed.put("rested")
        if what == "press":
            _primed(bed, her)
            bed.run(12.0)
        else:
            _lucky(bed, her)
            bed.dev["proc"]["lt"] = 1
        a = bed.act("fan", 0)
        b = bed.act("fan", 0)
        bed.run(52.0)
        ctx.check(a.ok and not b.ok and bed.dev["proc"]["s"][0]["air"] == 0 and bed.act("fan", 0).ok, "fanned in the %s: an hour, and then it can be asked again" % what)
    bed = ctx.bed(mind=False)
    her = bed.put("rested")
    _lucky(bed, her)
    bed.run(75.0)
    n, t, last, rose = her.n, bed.now, her.body.temp, 0
    ctx.check(last > 37.1, "a fever on its way up (%.2f)" % last)
    for _ in range(150):
        t += 1.0
        bed.k.ease(bed.H, bed.hive, bed.dev, 0, n, her.ah, 1.0, t)
        rose += n.body.temp > last + 1e-9
        last = n.body.temp
    ctx.check(rose == 0 and last <= 37.01, "eased, it is brought down and never climbs again (%d rises, %.2f)" % (rose, last))


def _keeper(ctx):
    bed = ctx.bed(mind=False)
    her = bed.woman("rested")
    now = bed.now
    d = {"n": 2, "t": now - 3 * DAY, "ts": [now - 6 * DAY, now - 3 * DAY], "peak": now}
    her.med["dose"] = dict(d)
    bed.dev["proc"]["kt"] = -1e9
    bed.far(1.0)
    ctx.near("the roots keep her titre on any shelf", her.med.get("titre", 0.0), TH.titre_of(d, now), rel=0.02)
    rows = bed.panel(None, "hive").vals.get("primed") or []
    ctx.check(len(rows) == 1, "and the hive's list names her (%s)" % (rows,))
    ctx.check(bed.io["loads"] == 0, "without opening a record")


def checks(ctx):
    for f in (_fever, _hard, _ways, _course, _press, _hands, _far, _last, _boughs, _again, _skipped, _breath, _keeper):
        f(ctx)
    return ctx.results
