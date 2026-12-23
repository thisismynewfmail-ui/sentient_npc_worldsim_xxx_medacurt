"""The Lull Censer's breath as pure functions (first builder's draft: no framework, not a kind module).  Run it: it checks
itself.  Event times are found in continuous time, never by counting calls, so one long step equals many short ones."""
HAZE_S = 120.0                        # clock s a breath's haze stands (2.4 game hours)
RISE_S = 2.0                          # the ribs contract
PURGE_S = 20.0                        # the vents clear it
HOLD_S = 20.0                         # the ward must stay at or over the mark this long
DAY = 1200.0                          # clock s in a game day
DAY_MAX = 6                           # breaths a game day
SED = 0.35                            # the strongest dose
DOSES = (0.35, 0.3, 0.2, 0.1)         # fixed strengths (sedate() finds its entry by strength)


def new():
    """dev["proc"]: t0 the last breath's start, v a purge's start, over since when the ward is over the mark."""
    return {"t0": None, "v": None, "over": None, "day": -1, "n": 0, "br": 0, "ch": 24.0}


def _nat(a):
    if a < 0.0 or a >= HAZE_S:
        return 0.0
    return a / RISE_S if a < RISE_S else 1.0 - (a - RISE_S) / (HAZE_S - RISE_S)


def level(p, now):
    """The haze 0..1 at a time; a purge can only lower it."""
    if p["t0"] is None:
        return 0.0
    lv = _nat(now - p["t0"])
    v = p["v"]
    if v is not None and now >= v:
        lv = min(lv, _nat(v - p["t0"]) * max(0.0, 1.0 - (now - v) / PURGE_S))
    return lv


def end(p):
    """When the haze is gone."""
    if p["t0"] is None:
        return -1e18
    e = p["t0"] + HAZE_S
    return e if p["v"] is None else min(e, p["v"] + PURGE_S)


def purge(p, now):
    if level(p, now) <= 0.0 or p["v"] is not None:
        return False
    p["v"] = now
    return True


def ready(p):
    """The first moment another breath may come: the full haze time after the last one began, purged or not - or a purge,
    which is care, would bring the next breath sooner."""
    return -1e18 if p["t0"] is None else p["t0"] + HAZE_S


def breathe(p, now):
    """One breath at `now`; False with nothing changed when a limit forbids it (the women's own limits are the caller's)."""
    d = int(now // DAY)
    if p["ch"] < 1.0 or now < ready(p) or (d == p["day"] and p["n"] >= DAY_MAX):
        return False
    if d != p["day"]:
        p["day"], p["n"] = d, 0
    p["n"] += 1
    p["br"] = (p["br"] + 1) % 1000
    p["ch"] -= 1.0
    p["t0"], p["v"] = now, None
    return True


def advance(p, dq, mark, now0, now1, ok=None):
    """Its own breaths over (now0, now1] with the ward's disquiet dq: the list of their times.  ok(t) -> may it (the
    women's limits: consciousness, SpO2, sedation; power; the cap)."""
    if dq < mark:
        p["over"] = None
        return []
    if p["over"] is None:
        p["over"] = now0
    out = []
    while True:
        # it listens for HOLD_S again after every haze, however long the ward has been loud: without that a higher mark could
        # breathe MORE often than a lower one (a dip under the high mark during the haze reset only the high one's wait)
        t = max(max(p["over"], ready(p)) + HOLD_S, now0)
        d = int(t // DAY)
        if d == p["day"] and p["n"] >= DAY_MAX:
            t = (d + 1) * DAY
        if t > now1 or (ok is not None and not ok(t)) or not breathe(p, t):
            return out
        out.append(t)


def dose(lv, resist=0.0):
    """The sedation strength for a haze level and a woman's learned resistance 0..1 (at most 40 % less)."""
    want = SED * max(0.0, min(1.0, lv)) * (1.0 - 0.4 * max(0.0, min(1.0, resist)))
    return next((s for s in DOSES if s <= want + 1e-9), 0.0)


def _check():
    import random
    rnd = random.Random(7)
    res = []

    def play(series, mark, step, ch=24.0):
        p, t, times = new(), 0.0, []
        p["ch"] = ch
        for dq, secs in series:
            e = t + secs
            while t < e - 1e-9:
                n = min(e, t + step(t))
                times += advance(p, dq, mark, t, n)
                t = n
        return p, times
    same = days = mono = True
    worst = 0
    for k in range(60):
        ser = [(rnd.random(), rnd.choice((30.0, 100.0, 400.0, 1200.0))) for _ in range(12)]
        ch = float(rnd.choice((3, 24)))
        big, tb = play(ser, 0.6, lambda t: 1e9, ch)
        for step in (lambda t: 1.0, lambda t: 7.3):
            sm, ts = play(ser, 0.6, step, ch)
            same = same and len(ts) == len(tb) and all(abs(a - b) < 1e-6 for a, b in zip(ts, tb)) and sm["ch"] == big["ch"]
        for d in {int(t // DAY) for t in tb}:
            c = sum(1 for t in tb if int(t // DAY) == d)
            worst = max(worst, c)
            days = days and c <= DAY_MAX
        prev = tb
        for m in (0.7, 0.8, 0.95):
            cur = play(ser, m, lambda t: 1e9, ch)[1]
            for T in list(cur):
                mono = mono and sum(1 for t in cur if t <= T) <= sum(1 for t in prev if t <= T)
            prev = cur
    res.append((same, "60 random wards: one long step breathes at the same times as steps of 1 s and 7.3 s"))
    res.append((days, f"never more than {DAY_MAX} breaths a game day (most seen: {worst})"))
    res.append((mono, "a higher mark never has more breaths by any time than a lower one"))
    sooner = True
    for k in range(300):                                       # a loud ward, purged at some moment of the first haze
        a, b = new(), new()
        ta = advance(a, 0.9, 0.6, 0.0, 2400.0)
        x = rnd.uniform(20.5, 139.0)
        tb = advance(b, 0.9, 0.6, 0.0, x)
        purge(b, x)
        tb += advance(b, 0.9, 0.6, x, 2400.0)
        sooner = sooner and len(tb) == len(ta) and all(abs(i - j) < 1e-6 for i, j in zip(ta, tb))
    res.append((sooner, "300 purges: the next breaths come no sooner and no more often"))
    lower = True
    for k in range(300):
        p = new()
        breathe(p, 0.0)
        q = dict(p)
        purge(q, rnd.uniform(0.1, 119.0))
        lower = lower and all(level(q, t / 2.0) <= level(p, t / 2.0) + 1e-9 for t in range(0, 260)) and end(q) <= end(p)
    res.append((lower, "300 purges: never a higher haze, never a later end"))
    top = max(dose(i / 100.0, r / 10.0) for i in range(101) for r in range(11))
    res.append((top == SED and dose(0.0) == 0.0, f"the strongest dose is {top}"))
    for good, what in res:
        print("ok  " if good else "FAIL", what)
    return all(g for g, _ in res)


if __name__ == "__main__":
    raise SystemExit(0 if _check() else 1)
