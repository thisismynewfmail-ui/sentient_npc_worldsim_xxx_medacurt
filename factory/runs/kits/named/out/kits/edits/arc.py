"""Item 9 + LL: the launch and the black start ask the spire; no gallery goes dark before a planned launch.  argv[1]: the root."""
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


sub("sentient/hollow/economy.py", [
    ('''    black_start(hive, deck, now, by)       a Wright's spark at a dark deck's trunk: charge 1.0 spent, the bank at 0.2
''', '''    black_start(hive, deck, now, by)       a Wright's spark at a dark deck's trunk: charge 1.0 spent, the bank at 0.2
    may_arc(H, hive, now)                  may the spire throw its bolt now?  (the running kinds that keep it are asked)
'''),
    ('''    """The kind's shed band, one higher for the doctrine's own WANTS kinds (2.5: SHED idles shed <= 2 "plus the
    doctrine's adjustment"); None: never shed.  RELEASE goes by the kind's own shed instead (_release_one)."""
    s = sp["shed"]
    if s is None:
        return None
    w = (sp["doctrine"] or {}).get("wants") or {}
    return s + 1 if _fin(w.get(hive.get("doctrine")), 1.0) > 1.0 else s
''', '''    """The kind's shed band, one higher for the doctrine's own WANTS kinds (2.5: SHED idles shed <= 2 "plus the
    doctrine's adjustment") and, within LAUNCH_NEAR_H of a planned launch, among production (3) for whoever fills the
    spire's pile (2.5's "Spark Gallery unless a launch is planned"); None: never shed.  RELEASE goes by the kind's own
    shed instead (_release_one)."""
    s = sp["shed"]
    if s is None:
        return None
    w = (sp["doctrine"] or {}).get("wants") or {}
    s = s + 1 if _fin(w.get(hive.get("doctrine")), 1.0) > 1.0 else s
    return max(s, 3) if "charge" in sp["makes"] and _launch_near(hive) else s


def _launch_near(hive):
    """Is a ship to go within LAUNCH_NEAR_H game hours (the Cantor's launch_plan)?"""
    eco = hive.get("eco") or {}
    plan = (eco.get("missions_v2") or {}).get("launch_plan")
    t = _fin(plan.get("t"), None) if isinstance(plan, dict) else None
    return t is not None and t - _fin(eco.get("t"), 0.0) <= LAUNCH_NEAR_H * GAME_HOUR
'''),
    ('''def black_start(hive, deck, now, by=None, H=None):
    """A Wright's spark at a dark deck's conduit trunk (the `spark` chore; deck 1..3): the spire's charge 1.0 spent,
    the bank set to 0.2, the deck lit.  False when the deck is not dark or the charge is short."""
''', '''def may_arc(H, hive, now):
    """May the spire throw its bolt now?  Whoever keeps the pile is asked before it is spent on one (a launch, a black
    start): every running machine whose kind answers `may_arc(H, hive, dev, now)` - the Spark Gallery: nobody's heart racing
    at its places, ninety seconds since the last (integration 5.3).  One no is a no; True where nobody keeps it.  A hook
    that breaks says no, and is said: whoever asks waits a bounded time only (ARC_TRIES)."""
    for dev in (hive.get("devices") or {}).values():
        fn = getattr(_kind(dev.get("kind")), "may_arc", None)
        if not callable(fn) or not running(dev):
            continue
        try:
            if not fn(H, hive, dev, now):
                return False
        except Exception:
            errors.report("the Hollow (economy): %s.may_arc" % dev.get("kind"), who=dev.get("id"))
            return False
    return True


def black_start(hive, deck, now, by=None, H=None):
    """A Wright's spark at a dark deck's conduit trunk (the `spark` chore; deck 1..3): the spire's charge 1.0 spent,
    the bank set to 0.2, the deck lit.  False when the deck is not dark or the charge is short - or the spire may not throw
    its bolt just now (may_arc; H given): he tries again, and the third time he strikes it all the same, for the dark and
    the cold of a whole deck weigh more than a fright (the bolt goes up the spire, through nobody)."""
'''),
    ('''    if _fin(hive["eco"]["line"].get("charge"), 0.0) < BLACK_CHARGE - 1e-9:
        return False
    draw_line(hive, "charge", BLACK_CHARGE)
''', '''    if _fin(hive["eco"]["line"].get("charge"), 0.0) < BLACK_CHARGE - 1e-9:
        return False
    no = pw["arc_no"] if isinstance(pw.get("arc_no"), list) and len(pw["arc_no"]) == 3 else [0, 0, 0]
    if H is not None and not may_arc(H, hive, now) and _fin(no[d], 0.0) + 1 < ARC_TRIES:
        no[d] = int(_fin(no[d], 0.0)) + 1
        pw["arc_no"] = no
        return False
    pw.pop("arc_no", None)
    draw_line(hive, "charge", BLACK_CHARGE)
'''),
])
s = open(W + "sentient/hollow/economy.py", encoding="utf-8").read()
import re
m = re.search(r"^BLACK_CHARGE[^\n]*\n", s, re.M)
line = m.group(0)
assert s.count(line) == 1
s = s.replace(line, line + '''ARC_TRIES = 3                       # the spire says "not now" (may_arc) this often at most: then a launch goes without, a dark deck does not
LAUNCH_NEAR_H = 6.0                 # game hours before a planned launch the spire's pile is not shed (2.5)
''')
compile(s, "economy", "exec")
open(W + "sentient/hollow/economy.py", "w", encoding="utf-8").write(s)
sub("sentient/hollow/cantor.py", [
    ('''    the need for charge); at dusk the ship goes when the spire holds 0.6 (spent at launch) - else no launch tonight."""
''', '''    the need for charge); at dusk the ship goes when the spire holds 0.6 (spent at launch) and may throw its bolt
    (economy.may_arc: nobody's heart racing at the gallery) - told "not now" it asks again at the next decisions, at the
    third there is no launch tonight, as with too little charge."""
'''),
    ('''    mv2["launch_plan"] = None
    if ECO.level(hive, "charge") < LAUNCH_CHARGE or H.ships is None or not _units(H, hive, "pilot"):
        return None                                     # (no launch tonight)
''', '''    mv2["launch_plan"] = None
    if ECO.level(hive, "charge") < LAUNCH_CHARGE or H.ships is None or not _units(H, hive, "pilot"):
        return None                                     # (no launch tonight)
    if not ECO.may_arc(H, hive, now):
        no = int(_fnum(plan.get("no"), 0.0)) + 1
        if no < ECO.ARC_TRIES:
            mv2["launch_plan"] = dict(plan, no=no)      # (not now: asked again at the next decision)
        return None
'''),
])
