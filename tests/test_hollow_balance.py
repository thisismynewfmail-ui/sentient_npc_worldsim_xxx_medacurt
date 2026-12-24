"""The factory's balance, short (economy_minds.md 11 with the audit's 3.3; plan.md WP-29): the harness, tools/
hollow_economy.py, run on the real registry for 3 game days x (small, medium, large) x (labor, harvest), each cell read
against H1, H2, H4, H5 (relaxed: every deck's bank at 0.5 for 80 % of the hours), H6, H7 and H9 as far as their makers and
users are live (plan 2.0); a short decline that must not deadlock; the cascades of a jammed Stair and of a heart cut down
without a handover, run by themselves from the day their kinds are live and until then on the kinds' own registry rows;
that every check can fail, and names what stood behind it; and the tool's own promises (the same seed the same run, files
only outside a repository, a matrix that goes on where it stopped).

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_balance.py [--pages] [--slow]

--pages prints every cell's page; --slow adds the tool's quick plan against the generator's whole one and the same run
under other hash seeds.  The 30-day matrix is a run of the tool, not of this file."""
import contextlib
import copy
import csv
import gc
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

T0 = time.process_time()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools"), os.path.join(ROOT, "tests")]
import hollow_economy as E                                                                                     # noqa: E402
from sentient.hollow import alloc as AL, background as BG, cantor as CT, economy as ECO, growth as GR, kindspec as KS  # noqa: E402

SEED = 3
WIDE = 3                            # (what more movers would have been sent to do: asked every third time they ran out)
# seconds of a quiet core (hollowstand.Pace: whatever else the machine does): the audit's ten (3.3) were set with fourteen
# kinds live; every kind that goes live adds its own work to every beat of every run here
BUDGET = 10.0 + 0.1 * max(0, len(KS.live_kinds()) - 14)
PAGES, SLOW = "--pages" in sys.argv, "--slow" in sys.argv
fails, excused, took = [], [], {}


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        fails.append(what)
    return bool(ok)


pace = E.HS.Pace(4)                 # (how fast this machine is just now, looked at between the runs: hollowstand)


def guarded(fn):
    """A section: an exception in it is a failure of its own; what it took of the processor is told at the end."""
    def run(*a, **kw):
        t, own = time.process_time(), sum(pace.ms)
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s raised %s: %s" % (fn.__name__, type(e).__name__, e))
        finally:
            took[fn.__name__[4:]] = time.process_time() - t - (sum(pace.ms) - own) / 1000.0
            pace.tick(8)
    return run


# ====================================================================== the cells
def movers_cap():
    """The most moves the background lets be under way in a hive far away before it offers the allocator none."""
    return BG.IO_WRITES * max(1, int(round(BG.CANTOR_AT["far"] / BG.EVERY["far"])))


def known(e, r):
    """A check short today because of a fault of the game that is written down (WP-29's findings) - read from the run's
    own measurements, and only while its repair is not here; and sec_known runs a cell without the faults, where nothing
    may be short.  "" when nothing excuses it.  Four so far.  Two of the hive nobody looks at, repaired by WP-30
    (background.land_between and background.catch: with them here neither is excused):

    * background.io_moves counts every move under way as a record waiting to be written, so that at most 8 are under way in
      a hive far away, at some 3 game hours a trip: the movers run out, and a woman due out in a rush waits longer than two;
    * a woman whose session is long over and for whom no mover came is set down beside her machine (audit F3) and stands
      loose: in the world a Keeper takes her up again, out of it nobody does;

    and two of the balance (findings 5 and 8 of the same list, a decision of the economy's closer):

    * the Yoke takes two women tied by alloc.PAIR_TIE, and women taken one by one off the roads come nowhere near it: no
      beam is ever worked after the founding, the cisterns run dry, the vines and the drinking with them;
    * the Heart takes no woman whose nerve nobody knows, and before the Grading Carousel nobody reads it."""
    m, lo, dry, why = r["moves"], r["loose"], (r["empty"].get("yoke") or {}), str(e.get("why"))
    if e["id"] == "H9" and not hasattr(BG, "land_between") and m["most"] >= movers_cap() and m["ran out"]:
        return "%d moves under way are all the background allows, a trip takes %.1f gh: %d of %d decisions ran out of movers" % (
            movers_cap(), m["trip_gh"][0], m["ran out"], m["decisions"])
    if e["key"] == "H12.loose" and not hasattr(BG, "catch"):
        return "nobody takes a loose woman up out of the world: %d let go in %g days, %d taken up, %d loose now" % (
            lo["let go"], r["days"], lo["met"], lo["now"])
    if "tie" in dry and (e["key"] in ("H6.water", "H6.drink") or "water" in e["what"] + why and e["key"] in (
            "H1.debt", "H1.fed", "H12")):
        return "beams of the Yoke stood free %.0f gh: no two women tied by %s, the closest %s" % (
            dry["gh"], E._f(dry["tie"][1]), E._f(dry["tie"][0]))
    if e["key"] in ("S.heart", "S.back.chosen", "S.back.heart") and "nobody has graded her" in why \
            and not KS.live("carousel"):
        return "nobody grades a woman's nerve before the Grading Carousel is live, and the Heart takes no other"
    return ""


@contextlib.contextmanager
def without_the_faults():
    """The game with the known faults taken away and nothing else: a decision may post what the beats until the next one can
    land (ECONOMY 5.10, 9.3) - the records queued and the moves that land by then counted, not those still on their way -
    whoever stands loose is led to a pen within the beat, as the Keepers do in the world; two rested strangers may work a
    beam, no woman is founded alone at one, and the cisterns are founded as full as economy.LINE0 has them, however many."""
    beat, found = E.Meter.beat, E.World.__init__

    def world(self, *a, **kw):
        found(self, *a, **kw)
        H, hive = self.H, self.hive
        for dev in H.devices.devices_of(hive, "yoke"):
            alone = [x for x in dev.get("occ") or () if x]
            if len(alone) == 1:
                H.devices.release_record(alone[0], "moved")
                H.pen_put_record(hive, H.pen_for(hive), alone[0])
        hive["eco"]["water_u"] = ECO.LINE0["water"] * ECO.cap_of(hive, "water")

    def io_moves(H, hive):
        t = BG.tier(H, hive)
        soon = sum(1 for m in hive.get("moves") or () if m["eta"] <= H.now() + BG.CANTOR_AT[t])
        return max(0, min(BG.IO_MOVES, BG.IO_WRITES * max(1, int(round(BG.CANTOR_AT[t] / BG.EVERY[t]))) - BG.queued(hive) - soon))

    def met(self, *a):
        H, hive = self.w.H, self.w.hive
        for nid in hive["captives"]:
            if ((H.s.npcs.index.get(nid) or {}).get("taken") or {}).get("stage") == "loose":
                H.pen_put_record(hive, H.pen_for(hive), nid)
        return beat(self, *a)
    with E.Patch() as p:
        p.set(BG, "io_moves", io_moves)
        p.set(E.Meter, "beat", met)
        p.set(E.World, "__init__", world)
        p.set(AL, "PAIR_TIE", 0.0)
        yield


def shorts(r):
    return [e for e in r["checks"] if e["decides"] and not e["pass"]]


def told(r, what):
    """One line a cell, a line for every check of its rule that is short - and for those a known fault excuses."""
    if PAGES:
        print(E.page(r))
    why = {e["key"]: known(e, r) for e in shorts(r)}
    bad = [e for e in shorts(r) if not why[e["key"]]]
    text = "%s: %s" % (what, "  ".join("%s %s" % (e["key"], E._f(e["value"])) for e in r["checks"] if e["decides"] and e["pass"]))
    for e in bad:
        text += "\n     short: %s %s: %s (%s)" % (e["key"], e["what"], E._f(e["value"]), e["bound"])
        text += "\n          from %.1f gh: %s" % (e["first"], e.get("why")) if "first" in e else ""
    check(not bad, text)
    for e in shorts(r):
        if why[e["key"]]:
            excused.append((r, e["key"]))
            print("     known short: %s %s (%s) - %s" % (e["key"], E._f(e["value"]), e["bound"], why[e["key"]]))


@guarded
def sec_cells():
    print("-- three game days of a hive of every size, a labour and a harvest one (ECONOMY 10.2's targets, short forms)")
    out = {}
    for size in E.SIZES:
        for doc in ("labor", "harvest"):
            r = out[size, doc] = E.run_cell(size, doc, SEED, 3.0, rule="short", wide=WIDE)
            pace.tick(8)
            told(r, "%s %s, %d women of %d places, %d devices" % (size, doc, r["women0"], r["capacity"], r["devices"]))
    keys = {e["key"] for r in out.values() for e in r["checks"] if e["decides"]}
    want = {"E0", "D0", "H1.debt", "H1.fed", "H2.cap", "H2.spill", "H4", "H5.half", "H7", "H9.load", "H9.late"}
    check(want <= keys and all(r["beats"] == 72 and len(r["rows"]) == 72 for r in out.values()),
          "every cell ran its 72 game hours and was read against H1, H2, H4, H5, H7 and H9 (missing: %s)" % (
              sorted(want - keys) or "none"))
    lines = {e["key"].split(".")[1] for r in out.values() for e in r["checks"] if e["id"] == "H6"} - {"founding", "drink"}
    print("     H6: lines with a live maker: %s; the others stood on their founding values" % (
        ", ".join(sorted(lines)) or "none yet"))
    return out


@guarded
def sec_known():
    """An excuse has to prove itself: the smallest cell that shows most of the faults, run again without them."""
    if not excused:
        print("-- nothing was excused by a known fault")
        return
    print("-- the faults the excuses name are the causes: the same hive, women and dice without them")
    groups = {}                                         # (a steady cell for the balance, a cut heart's own run for the nerve)
    for r, k in excused:
        groups.setdefault(r["scenario"] == "no_heart", []).append((r, k))
    for heart, mine in sorted(groups.items()):
        r = max((r for r, _ in mine), key=lambda r: (len({k.split(".")[0] for x, k in mine if x is r}), -r["women0"]))
        with without_the_faults(), graded("inmost") if heart else contextlib.nullcontext():
            q = E.run_cell(r["size"], r["doctrine"], SEED, r["days"], r["scenario"], rule="short", wide=WIDE)
        if PAGES:
            print(E.page(q))
        was = [k for x, k in mine if x is r]
        by = {e["key"]: e for e in q["checks"]}
        check(not shorts(q), "%s %s %s, short of %s as the game is: without the faults %s, nothing short%s" % (
            r["size"], r["doctrine"], r["scenario"], " and ".join(was), ", ".join("%s %s" % (k, E._f(
                by[k]["value"])) for k in was if k in by), "".join("\n     short: %s %s (%s): %s" % (
                    e["key"], E._f(e["value"]), e["bound"], e.get("why")) for e in shorts(q))))


SHORT = {"decline": 3.0, "no_heart": 0.75, "sabotage:stepmill:jam:5": 0.75, "wounds": 0.5}      # (days; the others: the tool's)


@guarded
def sec_scenarios():
    print("-- the scenarios of ECONOMY 10.4")
    mine = [k for ks, _ in E.WAVES.values() for k in ks]
    bad = [s for _, own in E.WAVES.values() for s in own if E.Scenario(s, 10.0).bad or E.Scenario(s, 10.0).skip() == ""]
    check(sorted(mine) == sorted(KS.FACTORY_KEYS) and len(set(mine)) == len(mine) and not bad,
          "--wave: the six waves hold the %d kinds of the factory, each once, and only scenarios there are" % len(mine))
    for text in E.SCENARIOS[1:]:
        sc = E.Scenario(text, 1.0)
        why = sc.skip()
        if sc.bad:
            check(False, "%s: %s" % (text, sc.bad))
        elif why:
            print("skip " + why)
        elif text not in SHORT:
            print("note %s: live, a run of the tool (tools/hollow_economy.py --scenario %s)" % (text, text))
        else:
            r = E.run_cell("small", "labor", SEED, SHORT[text], text, rule="short")
            told(r, "%s, %g days, %s" % (text, r["days"], r["lever"]["what"]))
            e12 = next(e for e in r["checks"] if e["key"] == "H12")
            why = "" if e12["pass"] else known(e12, r)
            check(e12["pass"] or why, "%s: no deadlock - every line runs or its fallback does, no care owed for a day, nobody "
                                      "left in a dormant hive (%s%s)" % (text, E._f(e12["value"]), ", known: " + why if why else ""))
            if why:
                excused.append((r, "H12"))
            if text == "decline":
                gone = int(round(r["women0"] * E.GONE_SHARE))
                check(r["women0"] - r["women"] == gone > 0 and r["missions"]["taken"] == 0,
                      "decline: a quarter of the women gone (%d of %d), nobody taken" % (gone, r["women0"]))


@guarded
def sec_cascades():
    """The cascades before their kinds are live: on the kinds' own registry rows (E.as_live), so that the day a wave makes
    one live its scenario runs by itself, on numbers already seen to work."""
    rows = [k for k in ("stepmill", "inmost", "bellows") if not KS.live(k)]
    if not rows:
        return
    print("-- a jammed Stair, a heart cut down, a fight: until their kinds are live, on their registry rows alone")
    was = {t: E.Scenario(t, 1.0).skip() for t in E.SCENARIOS}
    with E.as_live(rows) as taken:
        now = {t: E.Scenario(t, 1.0).skip() for t in E.SCENARIOS}
    want = {t for t in E.SCENARIOS if any(k in t for k in taken) or {"no_heart": "inmost", "wounds": "bellows"}.get(t) in taken}
    check({t for t in E.SCENARIOS if was[t] and not now[t]} == want and {
        t: E.Scenario(t, 1.0).skip() for t in E.SCENARIOS} == was,
          "with %s live %s run, and are skipped again without them" % (" and ".join(taken), ", ".join(sorted(want))))
    for text, kind, must in (("sabotage:stepmill:jam:5", "stepmill", ("stopped", "torque", "torque.fb", "torque.need", "free")),
                             ("no_heart", "inmost", ("heart", "flow", "stumble", "back.chosen", "back.heart")),
                             ("wounds", "bellows", ("mend", "target", "seats"))):
        if kind in rows:
            with graded(kind):
                r = E.run_cell("small", "labor", SEED, SHORT[text], text, rule="short", live=rows, keep=True)
            if PAGES:
                print(E.page(r))
            by = {e["key"]: e for e in r["checks"]}
            must = ["S." + k for k in must + ("F1.hours", "F1.held", "F1.expo")]
            bad = [k for k in must if k not in by or not by[k]["pass"]]
            check(not bad and not r["errors"], "%s (%s): %s%s" % (text, r.get("lever", {}).get("what"), "; ".join("%s %s" % (
                by[k]["what"], E._f(by[k]["value"])) for k in must if k in by and k not in bad), "".join(
                    "\n     short: %s" % (k if k not in by else "%s %s: %s (%s)" % (k, by[k]["what"], E._f(by[k]["value"]), by[
                        k]["bound"])) for k in bad)))
            if kind == "stepmill":
                cascade_can_fail(r["_run"])


@guarded
def sec_why():
    """The page's reasons for an empty machine, each against the allocator's own fit of the women who were free for it."""
    print("-- why a machine stands empty: what the page says and what the allocator weighed")
    W, real, seen, wrong = E.Meter.WORDS, E.Meter.unstaffed, {}, []

    def unstaffed(self, D, snap, now, bg, moves=()):
        real(self, D, snap, now, bg, moves)
        gone, left = {x.nid for x in moves}, bg - sum(1 for x in moves if x.via == "bg")
        want = AL.wants(AL.need_vector(D.levels), snap)
        for k, (_, no, sent, _) in self.gate.items():
            if k in D.plan.hearts or k in self.short:
                continue
            if k in D.plan.pairs:
                ok = [c for c in D.women if CT._ready(D, c) and c["nid"] not in gone and c.get(
                    "kind") != k and AL._work_ok(D, D.plan.kinds[k], c, D.ctx(c))]
                two, beam = len(ok) > 1, any(q[3] > 1 for q in D.free[k])
                pair = two and max(AL.tie(a, b) for i, a in enumerate(ok) for b in ok[i + 1:]) >= AL.PAIR_TIE
                seen["pairs"] = seen.get("pairs", 0) + 1
                if (W[8] in no) != (beam and two and not pair) or (W[9] in no) == beam:
                    wrong.append("%.0f gh %s: %s (%d may, a beam %s, a pair %s)" % (now / E.GH, k, no, len(ok), beam, pair))
                continue
            best = max([AL.fit(c, k, snap, now) for c in snap["cands"] if c["nid"] not in gone] or [0.0])
            why, v, few = max(no, key=no.get), want[k] * best, AL.THRESHOLD / 0.75     # (her way there: up to a quarter)
            t = why if why in W else "a gate's clause"
            seen[t] = seen.get(t, 0) + 1
            if not {W[1]: best > 0.0 and left <= 0, W[2]: 0.0 < v < few, W[6]: False,
                    W[4]: v >= AL.THRESHOLD and v * AL.DIMINISH ** sent < few,
                    W[5]: D.plan.kinds[k].draw and v >= AL.THRESHOLD}.get(why, best == 0.0):
                wrong.append("%.0f gh %s: %s (want %.3f, best %.3f, %d sent)" % (now / E.GH, k, why, want[k], best, sent))
    runs = []
    for fn in (unstaffed, lambda *a, **kw: None):
        with E.Patch() as p:
            p.set(E.Meter, "unstaffed", fn)
            runs.append(E.run_cell("small", "harvest", SEED, 1.0, rule="short", wide=0))
    check(not wrong and not runs[0]["blind"] and len(seen) >= 4, "%d reasons, each the allocator's own: %s (wrong: %s)" % (
        sum(seen.values()), ", ".join("%s %d" % x for x in sorted(seen.items(), key=lambda x: -x[1])), wrong[:3] or "none"))
    check(runs[0]["rows"] == runs[1]["rows"], "the run is the same whether they are asked for or not (%d rows)" % len(
        runs[0]["rows"]))


@guarded
def sec_ahead():
    """--as-live: the balance a wave will leave, read before its devices are written."""
    stubs = [k for k in KS.FACTORY_KEYS if not KS.live(k)]
    if not stubs:
        return
    print("-- a look ahead: the kinds not live yet on the designs' rows")
    kept = {k: copy.deepcopy(KS.SPECS[k]) for k in KS.SPECS}
    with E.as_live(stubs):
        bare = [k for k in stubs if KS.field(k, "holds", 2) and KS.field(k, "slots", 2) and not KS.field(k, "session", 2)]
        dim = [k for k in stubs if not KS.live(k)]
    changed = [k for k in kept if KS.SPECS[k] != kept[k]]
    check(not (bare or dim or changed), "%d kinds taken as live, each that holds someone with a session (without: %s), every row "
                                        "put back (changed: %s)" % (len(stubs), bare or "none", changed or "none"))
    # (from the first Somnarium on a shift's roster staffs labour, not the wants: the page has to say who kept them out too)
    r = E.run_cell("small", "labor", SEED, 0.5, rule="short", wide=0, live=("somnarium", "stepmill", "galley"))
    late = {k: v for k, v in r["empty"].items() if v["shift"]}
    said = " wanted by the shift " in " ".join(E.page(r).split())
    check(late and said and not r["blind"] and all(0.99 < sum(v["why"].values()) for v in late.values()),
          "the machines a shift's roster left short say why: %s" % "; ".join("%s %s gh, %s" % (k, E._f(v["gh"]), max(
              v["why"], key=v["why"].get)) for k, v in sorted(late.items())))


@contextlib.contextmanager
def graded(kind):
    """no_heart's hive: its women graded, as the Grading Carousel (wave 3) will have done - her nerve from her courage and
    her self-control, written as it writes it.  Nothing else in the game reads anyone's nerve yet, and the Heart's gate
    never takes a woman whose nerve nobody knows (audit F1(3)): without this no hive finds a second heart (WP-29's findings)."""
    def world(self, *a, **kw):
        found(self, *a, **kw)
        for nid in self.hive["captives"]:
            sm = self.s.npcs.index[nid]
            self.hive["ledger"][nid] = {"t": max(0.1, self.now()), "g": {"c": 1.0, "nerve": round(min(1.0, 0.15 + 0.4 * float(
                sm.get("courage", 0.5)) + 0.3 * float(sm.get("sc", 0.5))), 3)}}
    found = E.World.__init__
    with E.Patch() as p:
        if kind == "inmost" and not KS.live("carousel"):
            p.set(E.World, "__init__", world)
        yield


def cascade_can_fail(run):
    """A cascade's checks fail when what they read is not there: the jam's own trace, one thing changed in it."""
    def reread(change):
        tr, got = run.tr, {}
        run.tr = copy.deepcopy(tr)
        try:
            change(run.tr)
            with E.as_live(["stepmill"]):
                E.signature(run, run.side, lambda key, what, value, bound, ok, *a, **kw: got.__setitem__(key, bool(ok)))
        finally:
            run.tr = tr
        return got

    def each(f):
        return lambda tr: [f(x) for x in tr.t]

    def longer(i):
        def f(tr):
            d = (tr.then or (tr.held, tr.expo))[i]
            d["n1"] = d.get("n1", 0.0) + 24.0
        return f
    plants = [("S.F1.hours", each(lambda x: x.update(planned=x["planned"] + 99.0))), ("S.F1.held", longer(0)),
              ("S.F1.expo", longer(1)), ("S.stopped", each(lambda x: x["runs"].update(stepmill=True))),
              ("S.torque", each(lambda x: x["line"].update(torque=0.4))), ("S.torque.fb", each(lambda x: x.update(fb=[]))),
              ("S.torque.need", each(lambda x: x["needs"].update(torque=0.5)))]
    missed = [k for k, change in plants if reread(change).get(k, True)]
    still, run.m.still = run.m.still, 24.1              # (and a tag that never ends: nobody sent to work for a day)
    missed += ["S.free"] if reread(lambda tr: None).get("S.free", True) else []
    run.m.still = still
    check(not missed and all(reread(lambda tr: None)[k] for k, _ in plants),
          "the jam's %d signs and F1(2)'s three each fail when their part is not there (missed: %s)" % (
              len(plants) - 2, missed or "none"))


# ====================================================================== every check can fail
@guarded
def sec_broken():
    print("-- a hive broken on purpose is told from a sound one, and by its name")
    real_step, real_io = GR.step, BG.IO_WRITES

    class Broken(E.World):
        """The hive founded, then: whatever makes gel, power or lumen broken, its gel and cells gone, its decks at a tenth,
        one woman's body past a mark."""

        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            hive = self.hive
            for dev in hive["devices"].values():
                if any(dev["kind"] in KS.kinds_making(res, 2) for res in ("gel", "power", "lumen")):
                    dev["broken"] = True
            hive["eco"]["stock"]["gel"] = 0.0
            ECO._take(hive, "lumen", ECO.lumen_total(hive))
            hive["eco"]["power"]["bank"] = [0.1] * 3        # (dark before a Wright has mended a wheel: he does, in a day)
            at = self.s.npcs.index
            nid = next(n for n in hive["captives"] if ":frame:" in ":" + str((at[n].get("taken") or {}).get("dev")) + ":")
            at[nid]["failing"] = {"v": "plasma", "t": 0.0}

    def step(H, hive, *a, **kw):
        if H.now() > 20 * E.GH:
            raise RuntimeError("planted")
        return real_step(H, hive, *a, **kw)
    err = io.StringIO()
    with E.Patch() as p, contextlib.redirect_stderr(err), contextlib.redirect_stdout(io.StringIO()):
        p.set(E, "World", Broken)
        p.set(GR, "step", step)
        r = E.run_cell("small", "harvest", SEED, 1.25, rule="full")
    by = {e["key"]: e for e in r["checks"]}
    short = sorted(k for k, e in by.items() if not e["pass"])
    check(not by["E0"]["pass"] and "RuntimeError" in by["E0"]["why"], "E0: an error of the game's code is counted and "
                                                                     "named (%s)" % by["E0"].get("why"))
    check(not by["H1.debt"]["pass"] and by["H1.debt"]["value"] > 24 and "vine" in by["H1.debt"]["why"],
          "H1: with the vines broken care goes short of gel and is owed for %s gh; the page says whose fault (%s)" % (
              E._f(by["H1.debt"]["value"]), by["H1.debt"].get("why")))
    check(not by["H5.half"]["pass"] and not by["H5.dark"]["pass"] and "dynamo" in by["H5.dark"]["why"],
          "H5: with nothing to make power or cells and the decks at a tenth they go dark, first at %s gh: %s" % (
              E._f(by["H5.dark"].get("first", -1)), by["H5.dark"].get("why")))
    check(not by["H7"]["pass"] and "plasma" in by["H7"]["why"], "H7: a body past its mark in the hive's hands is seen, whose "
          "and where (%s)" % by["H7"].get("why"))
    check(not by["H12"]["pass"], "H12: a care debt past its day is a deadlock (%s)" % E._f(by["H12"]["value"]))
    check(not by["H12.mend"]["pass"] and "for want of 1 bloom" in by["H12.mend"]["why"] and "made by nobody" in by["H12.mend"]["why"],
          "H12: machines torn with nothing to mend them stand so for good, and the part is named (%s)" % by["H12.mend"].get("why"))
    print("     short in the broken hive: %s" % ", ".join(short))
    check(BG.IO_WRITES == real_io and GR.step is real_step, "the tool's own patches are gone after a run")
    with E.Patch() as p:
        p.set(E._classes()["Hollow"], "_prefill", lambda *a, **kw: None)
        try:
            why = "it ran: %s" % E.run_cell("small", "harvest", SEED, 0.05)["women0"]
        except RuntimeError as e:
            why = str(e)
    check("founded with 0 women" in why, "a hive founded with nobody in it is no run (%s)" % why)


@guarded
def sec_can_fail(cell):
    print("-- every check fails when its number does (a run's own meter, one number changed)")
    run = cell["_run"]
    base = {e["key"]: e["pass"] for e in cell["checks"]}

    def reread(change, scenario=None, **res):
        """The run read again with one thing changed on a copy of its meter."""
        m0, hive = run.m, run.w.hive
        m, eco = copy.copy(m0), hive["eco"]
        for k in ("first", "mean", "band", "active", "sat", "full", "debt", "floor", "asks", "late", "long", "n", "down",
                  "modelled"):
            setattr(m, k, copy.deepcopy(getattr(m0, k)))
        stats = copy.deepcopy(eco["stats"])
        r = dict(cell, rule="full", **res)
        try:
            with E.Patch() as p:
                change(m, eco["stats"], p)
                run.m = m
                E.report(r, run)
        finally:
            run.m = m0
            eco["stats"] = stats
        return {e["key"]: e for e in r["checks"]}

    def mean(name, v):
        return lambda m, st, p: m.mean.__setitem__(name, [v * m.T, m.T, v, v])

    def made(res, made_, used, spill):
        def f(m, st, p):
            for k, v in (("made", made_), ("used", used), ("spill", spill)):
                st.setdefault(k, {})[res] = (m.stats0.get(k) or {}).get(res, 0.0) + v
        return f

    def modelled(m, st, p):
        real = ECO._modelled
        p.set(ECO, "_modelled", lambda hive, k: k in ("torque", "rhythm", "water") or real(hive, k))
        for k in ("ok:torque", "rhythm", "ok:water"):
            m.mean[k] = [0.2 * m.T, m.T, 0.0, 1.0]
        m.debt["water"] = [2.0, 0.5, 3.0]

    def maker(kind, res, eats=False):
        def f(m, st, p):
            real = KS.flow_graph

            def graph(*a, **kw):
                g = copy.deepcopy(real(*a, **kw))
                g["eats" if eats else "makes"].setdefault(res, []).append(kind)
                return g
            p.set(KS, "flow_graph", graph)
        return f

    def both(*fs):
        return lambda m, st, p: [f(m, st, p) for f in fs]
    T = run.m.T
    plants = [
        ("E0", None, {"errors": ["KeyError in x.py:1 in f (x2)"]}),
        ("D0", maker("loom", "nosuch", eats=True), {}), ("D0", maker("loom", "nosuch"), {}),
        ("H1.debt", lambda m, st, p: m.debt.__setitem__("gel", [24.5, 1.0, 30.0]), {}),
        ("H1.fed", lambda m, st, p: m.sat.__setitem__(("vine", "gel"), [0.8 * T, T]), {}),
        ("H2.cap", lambda m, st, p: m.full.__setitem__("plates", 1.01), {}),
        ("H2.spill", made("gems", 100.0, 30.0, 200.0), {}),
        ("H3", lambda m, st, p: m.active.__setitem__("frame", 0.0), {}),
        ("H4", made("lumen", 100.0, 29.0, 0.0), {}),
        ("H5.bank", lambda m, st, p: m.band[1].update(full=0.6 * T), {}), ("H5.half", mean("bank50:3", 0.79), {}),
        ("H5.dark", lambda m, st, p: m.band[2].update(failed=0.5), {}),
        ("H5.release", lambda m, st, p: m.band[0].update(release=0.02 * T), {}),
        ("H6.torque", modelled, {}), ("H6.rhythm", modelled, {}), ("H6.water", modelled, {}), ("H6.drink", modelled, {}),
        ("H6.founding", lambda m, st, p: m.mean.__setitem__("sap", [0.6 * T, T, 0.5, 0.7]), {}),
        ("H7", lambda m, st, p: m.floor.append([5.0, "n1", "blood"]), {}),
        ("H7", lambda m, st, p: m.asks.__setitem__("n1", [5.0, 5.0, "failing:blood", "frame", 1]), {}),
        ("H8.full", mean("rec_ok", 0.79), {}), ("H8.wait", lambda m, st, p: m.long.__setitem__(("n1", 3.0), "drained"), {}),
        ("H9.load", lambda m, st, p: m.n.update(short=int(m.n["offered"])), {}),
        ("H9.late", lambda m, st, p: m.late.__setitem__(("n1", 3.0), "drained"), {}),
        ("H10.dosed", both(maker("frame", "serum"), lambda m, st, p: m.n.update(dosed=6, undosed=4)), {}),
        ("H10.grounded", lambda m, st, p: m.n.update(dosed=6, undosed=0, lapsed=3), {}),
        ("H10.flown", both(maker("frame", "charge"), lambda m, st, p: m.n.update(planned=10, flown=6)), {}),
        ("H11", mean("holding", 0.66), {}), ("H11", mean("holding", 0.34), {}),
        ("H12", lambda m, st, p: m.down.__setitem__("torque", 1.0), {}),
        ("H12", lambda m, st, p: setattr(m, "dorm", [5.0, 12, 3]), {}),
        ("H12.loose", lambda m, st, p: setattr(m, "alone", 24.1), {}),
        ("H12.mend", lambda m, st, p: setattr(m, "unmended", 24.1), {})]
    missed = []
    for key, change, res in plants:
        got = reread(change or (lambda m, st, p: None), **res)
        e = got.get(key)
        if e is None or e["pass"]:
            missed.append("%s (%s)" % (key, "not there" if e is None else "passes with %s" % E._f(e["value"])))
    ids = {k.split(".")[0] for k, _, _ in plants}
    check(not missed, "%d planted numbers, each caught by its own check (missed: %s)" % (len(plants), missed or "none"))
    v = cell["means"]["torque"][0]

    def look(off, wide=0.0):
        """H13 on torque `off` apart at the other step, every other run `wide` more and less: (met, the runs it took)."""
        made = []

        def run_cell(**kw):
            made.append(kw["dt"])
            x = v + (off if kw["dt"] == 20.0 else 0.0) + (wide if kw["dice"] % 2 else -wide)
            return dict(cell, dt=kw["dt"], means=dict(cell["means"], torque=[x, x, x]))
        with E.Patch() as p:
            p.set(E, "run_cell", run_cell)
            r = dict(cell, checks=[], rule="full", means=dict(cell["means"], torque=[v - wide] * 3))
            return E.step_runs(r, {"dt": 50.0})["pass"], len(made)
    h13 = [look(0.049), look(0.06), look(0.06, 0.02), look(0.14, 0.06), look(0.14, 0.01), look(0.3, 0.06)]
    check(h13 == [(True, 3), (False, 9), (True, 3), (True, 9), (False, 9), (False, 9)],
          "H13: 0.049 apart passes and 0.06 does not; 0.06 among scattered runs passes at the first look, 0.14 among widely "
          "scattered ones at the second; 0.14 among steady ones and 0.3 among any do not (met, runs made: %s)" % h13)
    again = {e["key"]: e["pass"] for e in reread(lambda m, st, p: None).values()}
    check(ids | {"H13"} >= {"H%d" % i for i in range(1, 14)} and all(again[k] == v for k, v in base.items()),
          "H1 to H13 are all among them; unchanged, the run reads as it did")


# ====================================================================== the tool's own promises
@guarded
def sec_tool():
    print("-- the tool: the same seed the same run, its files outside a repository, a matrix that goes on")
    out = tempfile.mkdtemp(prefix="balance_")

    def main(*argv):
        o, e = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(o), contextlib.redirect_stderr(e):
            rc = E.main(list(argv))
        return rc, o.getvalue(), e.getvalue()
    try:
        base = ["--size", "small", "--doctrine", "harvest", "--days", "0.25", "--seed", str(SEED), "--no-h13"]
        rc, text, _ = main(*(base + ["--out", out]))
        name = os.path.join(out, "eco_small_harvest_%d_steady" % SEED)
        with open(name + ".json") as f:
            j = json.load(f)
        with open(name + ".csv", newline="") as f:
            rows = list(csv.DictReader(f))
        lines = text.splitlines()
        check(rc == 0 and j["seed"] == SEED and len(rows) == 6 and {"bank1", "band3", "lumen", "torque", "S_gel", "women",
                                                                 "moves_made", "oldest_order"} <= set(rows[0])
              and all({"id", "value", "bound", "pass"} <= set(e) for e in j["checks"]) and "rows" not in j,
              "a run writes its JSON (%d checks, each with its value and pass or fail) and its CSV (a row a game hour: "
              "%d columns)" % (len(j["checks"]), len(rows[0])))
        wide = max(len(x) for x in lines[:-1])
        check(len(lines) <= 60 and wide <= 118 and "seed %d " % SEED in lines[0] and any(x.startswith("first wrong:") for x in lines),
              "its page is one screen (%d lines, %d wide), names its seed and what went wrong first" % (len(lines), wide))
        old = copy.deepcopy(j)                          # (as if the run before it had been another: a tuner's last number)
        old["means"]["bank1"][0], old["cell"] = 0.123, "code 0123456789ab"
        next(e for e in old["checks"] if e["key"] == "H7").update({"pass": False, "value": 3})
        with open(name + ".json", "w") as f:
            json.dump(old, f)
        _, text2, _ = main(*(base + ["--out", out]))
        with open(name + ".json") as f:
            j2 = json.load(f)
        check(all(j2[k] == j[k] for k in ("totals", "means", "moves", "missions", "built", "end")),
              "the same arguments make the same run, to the last figure")
        said = " ".join(text2.split())
        check("against the run it replaces (code 0123456789ab): H7 met (3 -> 0); bank1 .12 -> " in said and
              "against the run" not in text, "run again, the page says what changed against the run it replaces (%s)" % (
                  said[said.find("against the run"):].split("; files")[0].split(" files:")[0]))
        with E.Patch() as p:
            p.set(BG, "IO_MOVES", 1)                    # (one move a decision: they run out, however many there are to be)
            a, b = (E.run_cell("small", "labor", SEED, 0.5, wide=x) for x in (True, False))
        check(a["moves"]["ran out"] > 0 and all(a[k] == b[k] for k in ("totals", "means", "built", "missions")),
              "asking what more movers would have been sent to do changes nothing in the run (%d times it was asked)" % (
                  a["moves"]["ran out"]))
        rcs = [main(*(base + ["--out", os.path.join(ROOT, "eco")]))[0], main(*(base + ["--out", out, "--scenario", "nosuch"]))[0],
               main(*(base + ["--out", out, "--dt", "0"]))[0]]
        check(rcs == [2, 2, 2] and not os.path.exists(os.path.join(ROOT, "eco")),
              "an --out inside the repository, a scenario of no such name and a step of 0 are refused (%s)" % rcs)
        sc = [s for s in E.SCENARIOS if E.Scenario(s, 1).skip()][:1]
        m = ["--matrix", "--sizes", "small", "--doctrines", "harvest", "--seeds", str(SEED), "--days", "0.25", "--out", out,
             "--scenarios", ",".join(["steady"] + sc)]
        c0 = time.process_time()
        one = main(*m)
        c1 = time.process_time()
        two = main(*m)
        kept = [x for x in two[1].splitlines() if x.endswith("(kept)")]
        check(one[0] == two[0] == 0 and len(kept) == 1 + len(sc) and time.process_time() - c1 < 0.5 * max(0.2, c1 - c0),
              "the matrix keeps the cells it has (%d of %d the second time%s)" % (len(kept), 1 + len(sc), "" if not sc else
                                                                             "; one of them a scenario skipped"))
    finally:
        shutil.rmtree(out, ignore_errors=True)


@guarded
def sec_plan_slow():
    print("-- the quick plan against the generator's whole one (--slow)")
    from sentient.hollow import hive_gen2 as G
    for size, doc in (("small", "labor"), ("medium", "choir"), ("large", "harvest")):
        q, src = E.quick_plan(size, doc, SEED)
        full = G.build_hive2(SEED, doc, size, blocks=False)
        same = [k for k in ("devices", "alcoves", "pens", "stations", "doors", "tanks", "vaults", "extent", "gate", "nexus",
                            "skinvat", "gullet", "gullets", "belts", "decks", "capacity", "reserved", "half", "w", "d")
                if E.HS._plain(q.get(k)) != E.HS._plain(full.get(k))]
        check(not same, "%s %s: %d devices, the pens, stations, doors, tanks and vaults as the whole build lays them (%s; "
                        "differ: %s)" % (size, doc, len(q["devices"]), src, same or "none"))


@guarded
def sec_hash_slow():
    print("-- the same run under other hash seeds (--slow)")
    out = tempfile.mkdtemp(prefix="balance_")
    code = "import sys; sys.path[:0] = [%r]; import hollow_economy as E; r = E.run_cell('medium', 'labor', 3, 2.0); " \
           "print(E.hashlib.sha1(E.json.dumps([r[k] for k in ('totals', 'means', 'moves', 'missions', 'rows')], " \
           "sort_keys=True, " \
           "default=str).encode()).hexdigest())" % os.path.join(ROOT, "tools")
    got = []
    for h in ("0", "1", "77"):
        got.append(subprocess.run([sys.executable, "-B", "-c", code], cwd=out, capture_output=True, text=True, env=dict(
            os.environ, PYTHONHASHSEED=h, PYTHONDONTWRITEBYTECODE="1")).stdout.strip())
    shutil.rmtree(out, ignore_errors=True)
    check(len(set(got)) == 1 and len(got[0]) == 40, "medium labor, 2 days, under three hash seeds: one run (%s)" % got)


def main():
    gc.disable()                                        # (a run makes little garbage; the collector's walks are the suite's time)
    cells = sec_cells() or {}
    sec_scenarios()
    sec_known()
    sec_cascades()
    sec_ahead()
    sec_why()
    sec_broken()
    sec_can_fail(E.run_cell("small", "harvest", SEED, 0.5, rule="full", keep=True))
    sec_tool()
    cpu, slow = time.process_time() - T0 - sum(pace.ms) / 1000.0, pace.slow()
    parts = ", ".join("%s %.1f" % (k, v / slow) for k, v in took.items())
    check(cpu / slow < BUDGET, "the suite takes %.1f s of a quiet core (< %g s; it was %.1f s of this one, %.2f times as "
                               "slow): %s" % (cpu / slow, BUDGET, cpu, slow, parts))
    if SLOW:
        sec_plan_slow()
        sec_hash_slow()
    print("%d cells, %d failures" % (len(cells), len(fails)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
