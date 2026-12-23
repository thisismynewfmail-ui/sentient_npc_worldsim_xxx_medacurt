# DRAFT: the arbour's mending arithmetic as pure functions, to be pasted into dev_arbour.py (the package has no eighth file). One rule for tick and bg.
# Stage order for a limb: dress -> set -> cast -> knit. Times in clock seconds; GH = 50 s of clock = 1 game hour.
GH = 50.0
KNIT, FULL = 0.133, 0.8            # knit a gh, and where a break counts as mended
SET_S, CURE_S = 45.0, 50.0         # the traction; the resin's cure (CURE_S is MY number: the plan gives none)


def rate(study, eco, dust, drug):
    """How fast bone knits: the hive's medicine, the device's economy rate, geode dust in the cast, a stolen medicine spent on her."""
    return KNIT * (1.0 + 0.5 * study) * eco * (1.0 if dust else 0.5) * (1.3 if drug else 1.0)


def advance(c, dt, r):
    """Move one limb's chart c {stage, t, knit, cg} on by dt seconds at knit rate r; returns c. The leftover of a stage flows into the next one, so
    one long step equals many short ones (r must be constant over dt). 'cast' waits: the Wright's pour moves it on, never this function."""
    while dt > 0.0:
        s = c["stage"]
        if s == "set":
            use = min(dt, SET_S - c["t"]); c["t"] += use; dt -= use
            if c["t"] >= SET_S - 1e-9:
                c["stage"], c["t"] = "cast", 0.0
        elif s == "cure":
            use = min(dt, CURE_S - c["t"]); c["t"] += use; dt -= use
            c["cg"] = c["t"] / CURE_S
            if c["t"] >= CURE_S - 1e-9:
                c["stage"], c["t"], c["cg"] = "knit", 0.0, 1.0
        elif s == "knit":
            if r <= 0.0:
                return c
            need = (FULL - c["knit"]) / r * GH
            use = min(dt, max(0.0, need)); c["knit"] = min(FULL, c["knit"] + r * use / GH); dt -= use
            if c["knit"] >= FULL - 1e-9:
                c["stage"], c["knit"] = "done", FULL
        else:
            return c                      # 'cast' (waits for the pour), 'done'
    return c


if __name__ == "__main__":
    for r in (rate(0, 1, True, False), rate(1, 1.4, True, True), rate(0, 0.6, False, False)):
        for stage in ("set", "cure", "knit"):
            a = advance({"stage": stage, "t": 0.0, "knit": 0.0, "cg": 0.0}, 1200.0, r)
            b = {"stage": stage, "t": 0.0, "knit": 0.0, "cg": 0.0}
            for _ in range(1200):
                advance(b, 1.0, r)
            ok = a["stage"] == b["stage"] and all(abs(a[k] - b[k]) < 0.01 for k in ("t", "knit", "cg"))
            print("ok  " if ok else "FAIL", stage, "rate %.4f/gh" % r, "one step:", a["stage"], round(a["knit"], 4), "| 1200 steps:", b["stage"], round(b["knit"], 4))
    print("hours to mend at the plain rate: %.2f gh" % (FULL / rate(0, 1, True, False)))
