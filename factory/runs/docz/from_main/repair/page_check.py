"""Does docs/hollow.md say what the ledger does?  The code is measured on stand-ins (measure.py), the page's sentences
are read, the two are compared.  Run from a tree's root:

    page_check.py <page.md> [<page.md> ...] [--mutate]

For each page: what it claims against what was measured (a red line for each claim that is not so, and for each fact it
leaves out).  --mutate: the last page again against three changed copies of the code's behaviour (patched in this
process only), each of which must turn a line red - the check sees the rule, not only the words:
  M1  the heat target no longer read again inside the beat (_Window._rewant without its re-read)
  M2  the background no longer holding a beaten hive's record after its beat (its queue and budget emptied)
  M3  the heat line left alone where no device makes heat
  M4  the background keeping the old record when another hive of its id is beaten
  M5  something in the game clearing the tables and records at an unload ("nothing does yet" then wrong)
  M6  the temper line moved by who works, whatever the alarm
Exit 1 when the LAST page has a red line, or a mutation leaves it green.
"""
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import measure as M                                         # noqa: E402  (puts the tree's root first on the path)
from sentient.hollow import background as BG                # noqa: E402
from sentient.hollow import beat2                           # noqa: E402
from sentient.hollow import economy as ECO                  # noqa: E402


# ---------------------------------------------------------------------- what the code does
def facts(verbose=True):
    f = {"end": set(), "inside": set(), "neither": set(), "tau": dict(ECO.TAU)}
    for line, v in M.lines().items():
        g = v["got"]
        same = abs(g[120.0] - g[1.0]) <= 2e-4 and abs(g[20.0] - g[1.0]) <= 2e-4      # (the suite's own Z2 tolerance)
        rule = abs(g[120.0] - v["rule"]) <= 2e-3
        where = "inside" if same and not rule else "end" if rule and not same else "neither"
        f[where].add(line)
        if verbose:
            print("   %-7s %.4f -> %.4f tau %3.0f | 120 s on, beats of 1 s %.5f, 20 s %.5f, 120 s %.5f | the beat's-end "
                  "rule %.5f | %s" % (line, v["x0"], v["want"], v["tau"], g[1.0], g[20.0], g[120.0], v["rule"], where))
    un = M.unmade()
    f["unmade"] = un
    f["moves"] = set()
    for name, L in un.items():
        for k, v0 in ECO.LINE0.items():
            a = v0 if isinstance(v0, list) else [v0]
            b = L[k] if isinstance(L[k], list) else [L[k]]
            if any(abs(x - y) > 1e-6 for x, y in zip(a, b)):
                f["moves"].add(k)
        if verbose:
            print("   nobody makes anything, a game day on (%s): heat %s; every other line at its founding value: %s"
                  % (name, L["heat"], all((L[k] == v) for k, v in ECO.LINE0.items() if k != "heat")))
    bare, coil = M.brine(False), M.brine(True)
    f["brine"] = (bare, abs(bare - ECO.LINE0["brine"]) < 1e-9 and coil < bare - 1e-3, coil)
    if verbose:
        print("   brine a game day on, no maker of it: %.4f with no String, %.4f with one (founding %.2f)"
              % (bare, coil, ECO.LINE0["brine"]))
        print("   a line whose only maker is broken, a game day on (before, after; the same maker idle instead): %s"
              % (M.broken(),))
    f["reads"] = M.reads()
    if verbose:
        print("   the heat target read at %s s of one 120 s beat (the wheel at work; one lands where heat is needed at 30 "
              "s, one where it is not at 50 s)" % f["reads"])
    f["drop"] = {how: M.dropped(how) for how in ("read only", "settle", "beat2")}
    if verbose:
        for how, v in f["drop"].items():
            print("   dropped, %-9s: (its table kept, the background holds it) %s; after forget() %s%s"
                  % (how, v[0], v[1], "" if v[2] is None else "; the same before and after another hive of its id has its "
                                                             "first beat %s" % (v[2],)))
    f["temper"] = M.temper()
    f["callers"] = M.callers()
    if verbose:
        print("   temper a game day on, by (alarm, women in the Heart): %s" % f["temper"])
        print("   what in sentient/ lets the tables or the background's records go: %s" % (f["callers"] or "nothing"))
    return f


# ---------------------------------------------------------------------- what the page says
def squeeze(t):
    return re.sub(r"\s+", " ", t)


def claims(path):
    t = open(path, encoding="utf-8").read()
    m = re.search(r"^\* \*\*Lines\.\*\*(.*?)(?=^\* \*\*|\Z)", t, re.S | re.M)
    b = squeeze(m.group(1)) if m else ""
    c = {"bullet": b}
    names = re.search(r"Instantaneous \(([^)]*)\)", b)
    lst = set(re.findall(r"[a-z]+", names.group(1).replace("per deck", "").replace(" and ", " "))) if names else set()
    c["listed"] = lst
    at_end = None
    r = re.search(r"([^.:]*?)\bread(?:s)? their targets as the beat ends", b)
    if r:
        who = r.group(1)
        ex = re.search(r"All but ([a-z]+)", who)
        at_end = lst - {ex.group(1)} if ex else set(lst)
    c["at_end"] = at_end
    # heat's own rule: read again inside the beat, on what
    c["inside"] = bool(re.search(r"(heat|target)[^.]{0,220}\bread again\b[^.]{0,60}|[Hh]eat[^.]{0,80}reads its target again "
                                 r"(?:inside|within) the beat", b))
    c["inside_on"] = bool(re.search(r"whenever someone comes to or goes from a device that makes heat or needs it", b))
    c["turns"] = bool(re.search(r"at each turn of a power maker that makes heat too", b))
    c["keeps"] = bool(re.search(r"no built device makes keeps its founding value", b))
    c["keeps_but_heat"] = bool(re.search(r"line but heat that no built device makes keeps its founding value", b))
    c["brine_leaks"] = bool(re.search(r"\(brine leaks once a String is built\)", b))
    s = squeeze(t)
    c["drop_all"] = bool(re.search(r"dropped hive's table is let go with it", s))
    c["drop_exc"] = bool(re.search(r"hive `beat2` has run on is the exception: [^.]*?still hold its record", s))
    c["drop_until"] = bool(re.search(r"and so its table stays, until a world's unload clears them \(nothing does yet\) or "
                                     r"another hive of the same id has its first beat", s))
    c["heat_ends"] = bool(re.search(r"1\.0 on a deck where nothing needs heat, 0 where something does and none is made", b))
    c["temper_alarm"] = bool(re.search(r"\(temper follows the alarm\)", b))
    # the parenthesis of time constants: "20-60 s; temper and heat 120 s" or "20-60 s; temper 120 s" with "Heat (120 s)"
    c["tau_ok"] = bool(re.search(r"20-60 s; temper(?: and heat)? 120 s", b)) and (
        "temper and heat 120 s" in b or bool(re.search(r"120 s", b.split("temper 120 s")[-1])))
    return c


def compare(f, c, name):
    out = []

    def say(ok, what):
        out.append(ok)
        print(("ok   " if ok else "RED  ") + "[%s] " % name + what)
    say(c["at_end"] == f["end"], "the lines said to read their targets as the beat ends (%s) are those that do (%s)"
        % (", ".join(sorted(c["at_end"] or ())), ", ".join(sorted(f["end"]))))
    say(bool(c["inside"]) == ("heat" in f["inside"]), "heat's target %s read again inside the beat (%s): the page says %s"
        % ("is" if "heat" in f["inside"] else "is not", "measured", "so" if c["inside"] else "nothing of it"))
    land = any(abs(x - 30.0) < 0.05 for x in f["reads"])
    say(c["inside_on"] == land, "... when someone comes to a device that makes heat or needs it (measured: %s; the page: %s)"
        % (land, c["inside_on"]))
    turns = sum(1 for x in f["reads"] if abs(x % 20.0) < 0.05 and 0.0 < x)
    say(c["turns"] == (turns >= 5), "... and at the wheel's turns (measured: %d of them in the beat; the page: %s)"
        % (turns, c["turns"]))
    say(c["keeps"] and c["keeps_but_heat"] == ("heat" in f["moves"]) and f["moves"] <= {"heat"},
        "a line no built device makes keeps its founding value%s (measured to move: %s)"
        % (" but heat" if c["keeps_but_heat"] else "", ", ".join(sorted(f["moves"])) or "none"))
    say(c["brine_leaks"] == f["brine"][1], "... and brine leaks once a String is built, no maker of it there (measured: "
        "%.4f without, %.4f with; the page: %s)" % (f["brine"][0], f["brine"][2], c["brine_leaks"]))
    d = f["drop"]
    say(c["drop_all"] and not d["read only"][0][0] and not d["settle"][0][0],
        "a dropped hive's table is let go with it (read only: %s, settled alone: %s)"
        % ("kept" if d["read only"][0][0] else "gone", "kept" if d["settle"][0][0] else "gone"))
    say(c["drop_exc"] == d["beat2"][0][0], "... %s for one beat2 has run on (measured: %s; the page %s)"
        % ("but not" if d["beat2"][0][0] else "and so", "kept" if d["beat2"][0][0] else "gone",
           "names the exception" if c["drop_exc"] else "says nothing of it"))
    w = d["beat2"][2]                                       # (told by its mark: table kept, background holds) before, after
    until = w is not None and w[0] == (True, True) and w[1] == (False, False) and not f["callers"]
    say(c["drop_until"] == until, "... until another hive of its id has its first beat (measured: before %s, after %s), and "
        "nothing in the game clears it at an unload yet (%s); the page: %s"
        % (w and w[0], w and w[1], f["callers"] or "nothing", c["drop_until"]))
    h0, h1 = f["unmade"]["empty"]["heat"], f["unmade"]["a cradle in use on deck 2"]["heat"]
    ends = h0 == [1.0, 1.0, 1.0] and h1 == [1.0, 0.0, 1.0]
    say(c["heat_ends"] == ends, "heat with none made: 1.0 where nothing needs it, 0 where something does (measured: %s, %s; "
        "the page: %s)" % (h0, h1, c["heat_ends"]))
    tm = f["temper"]
    follows = tm[(0.0, 0)] == tm[(0.0, 1)] and tm[(1.0, 0)] == tm[(1.0, 1)] and tm[(0.0, 0)] < tm[(1.0, 0)] - 0.1
    say(c["temper_alarm"] == follows, "temper follows the alarm, not who works (measured by (alarm, women): %s; the page: %s)"
        % (tm, c["temper_alarm"]))
    t = f["tau"]
    say(c["tau_ok"] and all(20.0 <= t[k] <= 60.0 for k in ("torque", "rhythm", "flow", "nerve", "calm"))
        and t["temper"] == 120.0 and t["heat"] == 120.0, "the time constants are the code's")
    return all(out)


# ---------------------------------------------------------------------- the mutations
def m1():
    old = ECO._Window._rewant

    def rewant(self, devs):
        for dev in devs:
            self._set_occ(dev)
    ECO._Window._rewant = rewant
    # (and the target as the beat ends from its start, as the other lines: read once, with who is there at the end)
    init = ECO._Window._heat_init

    def heat_init(self):
        keep = (self.occ, self.pin, self.pout)
        self.occ, self.pin, self.pout = ECO.occupancy(self.H, self.hive), {}, {}
        try:
            init(self)
        finally:
            self.occ, self.pin, self.pout = keep
    ECO._Window._heat_init = heat_init

    def back():
        ECO._Window._rewant, ECO._Window._heat_init = old, init
    return back


def m2():
    old = beat2.run

    def run(H, hive, dtc, now):
        try:
            return old(H, hive, dtc, now)
        finally:
            BG._IOQ.pop((hive or {}).get("id"), None)
            BG._BUD.pop((hive or {}).get("id"), None)
    beat2.run = run

    def back():
        beat2.run = old
    return back


def m3():
    old = ECO.lines_settle

    def settle(H, hive, occ, h, now, devs=None, win=None):
        L = hive["eco"]["line"]
        h0 = list(L["heat"])
        made = ECO._tab(hive).makers.get("heat")
        got = old(H, hive, occ, h, now, devs, win)
        if not made:
            L["heat"] = h0
        return got
    ECO.lines_settle = settle

    def back():
        ECO.lines_settle = old
    return back


def m4():
    old = BG._queue, BG._budget

    def queue(hive):
        hid = hive.get("id")
        return BG._IOQ[hid] if hid in BG._IOQ else old[0](hive)

    def budget(hive, now):
        b = BG._BUD.get(hive.get("id"))
        if b is not None and b[3] is not hive:
            return [now, BG.IO_LOADS, BG.IO_WRITES, hive]
        return old[1](hive, now)
    BG._queue, BG._budget = queue, budget

    def back():
        BG._queue, BG._budget = old
    return back


def m5():
    old = M.callers
    M.callers = lambda: ["sentient/hollow/manager.py:1"]    # (as if an unload called it: "nothing does yet" is then wrong)

    def back():
        M.callers = old
    return back


def m6():
    old = ECO.lines_settle

    def settle(H, hive, occ, h, now, devs=None, win=None):
        a = hive.get("alarm")
        hive["alarm"] = 1.0 if any(occ.values()) else 0.0   # (temper by who works, whatever the alarm)
        try:
            return old(H, hive, occ, h, now, devs, win)
        finally:
            hive["alarm"] = a
    ECO.lines_settle = settle

    def back():
        ECO.lines_settle = old
    return back


def main():
    pages = [a for a in sys.argv[1:] if not a.startswith("--")]
    M.setup()
    try:
        print("== the code, measured")
        f = facts()
        ok = False
        for p in pages:
            print("== the page %s" % p)
            ok = compare(f, claims(p), os.path.basename(p))
            print("   -> %s" % ("GREEN" if ok else "RED"))
        bad = not ok
        if "--mutate" in sys.argv:
            for name, mut in (("M1 heat read as the beat ends", m1), ("M2 the background lets a beaten hive go", m2),
                              ("M3 heat kept where nothing makes it", m3),
                              ("M4 a reload does not take the old record's place", m4),
                              ("M5 something clears them at an unload", m5),
                              ("M6 temper by who works", m6)):
                back = mut()
                try:
                    print("== mutation %s, against %s" % (name, pages[-1]))
                    red = not compare(facts(verbose=False), claims(pages[-1]), "mutated")
                finally:
                    back()
                print("   -> %s" % ("RED, as it must be" if red else "GREEN: the check does not see this rule"))
                bad = bad or not red
        return 1 if bad else 0
    finally:
        M.teardown()


if __name__ == "__main__":
    sys.exit(main())
