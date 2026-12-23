"""The KindSpec registry (sentient/hollow/kindspec.py and kspec/*: the per-kind contract) over its 56 kinds - v1's 14,
the factory's 33 and the Works' nine (the eight machines of its transport, and the litters), each of those a stub (live
False: no hive builds one) until its package sets it live - with no world.  Nothing here knows which of the 33 and the
nine are live today: every check holds whatever their rows say.

  * R-3: every row validates at import - a live one strictly (every field a kind needs, and every field a holding kind
    needs), a stub leniently; the validator refuses an unknown field, an unknown DSL path, op, resource or posture, a
    verb class outside VERB_CLASSES + ("hive",), an unknown effect key, conscious_floor other than 0, a pose tuple that is
    not one a slot, a stub missing what a stub must give, a v2 override where it may not be;
  * audit 3.2's pin: the 485 block ids of every world before the factory, by name (tests/data/block_ids_v1.json), the
    factory's 34 after them (485-517 the kinds' anchors, 518 the console socket), the Works' nine after those (519-527,
    found by name), and every kind's anchor block where its row says (label, shape, colour, light);
  * the factory's 33 in every shared registry (WP-31): each kind's row, class, word module, test module, client entry,
    pose and page are there and say the same, and so do the generator's table (hive2/table.py: shape, places, tier, at
    least one in every hive) and the allocator's model (tests/data/registry47_model.json); a stub's modules are empty,
    a live kind's are not (its verbs come from its controls, its will flags are read, its lines are written).  The Works'
    nine the same, in their own client group (kinds_yard.js): their eight machines hold nobody and have no words of a
    captive's, and the generator's table and the allocator's model are held to a row of theirs as soon as they know it;
  * the DSL: defaults, the world-only body, junk, the lazy roll, the waiver; audit 3.4: compile_rule(rule)(ctx) equals
    test(rule, ctx) - and draws the same random numbers - on 2,000 seeded rules and contexts;
  * R-1: the anchor blocks are the rows' (set(blocks.HOLLOW_DEVICE) == set(SPECS), each block's label, shape, colour
    and light the row's); the kinds a hive builds are the live ones alone;
  * R-2 (today's values, exact since WP-13): set(devices.KINDS) == set(SPECS), and every registered kind - dev_basic's
    bones (which copy their row: dev_basic.from_spec, no literal left in them) and the dev_*.py classes over them -
    equals its row (label, noun, describe, slots, pose, free_label/free_s, holds, capacity, draw, passage, verbs, harsh,
    touches, the body's numbers, recovery, needs_power, med_drift, module, hooks, st); the modules' own constants (the
    rates and stops the rows document) and the minds' v1 tables (modes, will flags, line keys); the Echo Cistern's, the
    Sorting Maw's and the Memory Loom's decided describe and touches (A1, A2, D4, D5) checked against the decisions too,
    in both generators - the words they must name and must not, every touch a light pressure on the parts decided (the
    echo's head 0.1, the Maw's hands 0.2, the memory loom's head and forearms 0.1);
  * R-10: devices.CROWNED == kindspec.CROWNED; the kinds whose places are the hive's stock (Devices.capacity, v1
    hive_gen.CAPTIVE_KINDS) are the rows that hold and count (holds and capacity); the factory layout's places
    (hive2/table.KEEPING) are every kind that holds, the ones she only passes through too;
  * R-11's tables, world-free: the registry's exits, gates and lists against tests/fixtures/cantor_v1.py's verbatim
    v1 decisions (_stock's chain, _staff, _rested, the gallery's, first_station, _prefill's favourites, the crown's
    order, update_held's flags) on thousands of seeded women and hives - the same choices, the same random draws;
  * R-11 on 12 recorded fixture hives (seeded, on the stand-in H of tests/hollowstand.py): the live cantor._stock and
    _staff (registry-driven since WP-13), manager.first_station and manager._prefill against the fixture's frozen
    copies of the v1 code - the same orders, puts, pens, records, logs and random draws;
  * the accessors (recovery_for, rested with F-11's waiver, doctrine_wants, chores_for, will, flags, ...), D8's
    `distressing`, the shared numbers kindspec copies (GAME_HOUR, the doctrines, the verb classes, the castes, the
    vitals, the 32 documented modes) and the content words of every row's text;
  * R-9: docs/hollow.md's tables that name every kind, between the marks of tools/hollow_docs.py that writes them from the
    rows: every kind has its line, in the registry's order, and the hold.k section names every pose a held body takes. The
    numbers in them are the tool's own --check, for whoever closes a wave: a table behind the rows is told here, not failed;
  * R-12: tools/dump_kindspec.py --out <scratch> writes valid JSON equal to kindspec.dump(), which round-trips; a path
    inside the repository is refused, as hollow_docs.py's is;
  * the 13 things the factory's machines give a hand that reaches into them (integration.md 3.6): each an item with a
    drawn sprite, what it is good for in life.body's own effects, and Hush Resin good for nothing on a person;
  * kindspec imported in a clean interpreter loads nothing of the game but its own rows.

The suite's own time is CPU time: a machine busy with other suites never fails it.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tests/test_hollow_registry.py [seed]
"""
import ast
import contextlib
import copy
import importlib
import importlib.util
import inspect
import io
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

from sentient.hollow import kindspec as K          # noqa: E402

FAILS = []
V1_KINDS = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat",
            "rest", "nexus")
HOLDING = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "echo")
# the factory's 33 in the selection's order (plan.md Appendix B): their anchor blocks are 485-517 in this order, and 518 is
# the socket of a further place or console.  Never reordered: every saved factory keeps these numbers
FACTORY = ("carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler", "mimic", "lexicon",
           "ignition", "lung", "orrery", "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "inmost", "lattice",
           "murmur", "galvanic", "stepmill", "galley", "yoke", "palate", "somnarium", "mindseye", "mirrorhands",
           "throatway", "vigil", "ganglion")
# the Works' nine (the design of the factory's transport): their anchor blocks are 519-527 in this order.  Never reordered
WORKS = ("shunt", "hoist", "reacher", "stacks", "decanter", "sorter", "packer", "press", "litter")
LATER = FACTORY + WORKS             # what no first hive has: a stub until its package sets it live
ALL_KINDS = V1_KINDS + LATER
CROWN = ("loom", "dynamo", "stepmill", "galley")    # forced labour: only a crowned woman works these
# what the machines give a hand that reaches into them (integration.md 3.6), and what each may do for a person
ITEMS_3_6 = {"haem_flask": (), "clot_silk": ("stop_bleeding", "heal_part"), "ichor_vial": ("heal_part", "pain"),
             "serum_vial": ("cure_poison",), "bloom_flask": (), "hush_resin": (), "hive_band": (), "mimic_reel": (),
             "design_slate": (), "hand_spool": (), "drip_flask": ("food",), "home_gel": ("food",), "voice_reed": ()}
# what decisions.md, the errata and the audit allow the rows whose text WP-08 decided (A1 / D-2 the echo, A2 / D5 / D-5 the maw, D4 / D-6 the
# memory loom), in both generators: every touch a light pressure on one of these parts, at most this much; the describe
# names what was decided and none of the words of what was removed
DECIDED_TOUCH = {"echo": {"head": 0.1},                         # the resonator plate at the jaw line (A1: head <= 0.1)
                 "maw": {"l_hand": 0.2, "r_hand": 0.2},         # her hands only, pressure 0.2 or less (A2)
                 "memory": {"head": 0.1, "l_forearm": 0.1, "r_forearm": 0.1}}   # filaments on her hair; arms on the rests
DECIDED_NAMES = {"echo": ("seated", "jaw"), "maw": ("pockets", "band"), "memory": ("filaments", "hair")}
# every effect key integration.md 2.2 writes (the canonical per-kind table: its last column, 47 kinds), once each
EFFECTS_2_2 = (
    "-", "(step)", "false_sum", "freeze:census:1", "jam", "line_zero:calm@deck:0", "line_zero:flow:2",
    "line_zero:mainspring@dev:0", "line_zero:pneuma:0", "line_zero:sap:1", "lockout:2", "lockout:24", "nerve_zero:@deck:1",
    "shift_cut", "stale:alloc", "stale:designs", "stale:face", "stale:hands", "stale:home", "stale:ledger", "stale:lexicon",
    "stale:reading", "stale:reel", "stale:voice", "stock_spoil:bloom:flask", "stock_spoil:clotsilk:tray",
    "stock_spoil:ichor:150", "stock_spoil:ichor:tray", "stock_spoil:resin:all", "stock_spoil:serum:session",
    "stock_spoil:towndust:2", "stop", "take:bloom_flask:1", "take:clot_silk:1", "take:design_slate:1", "take:drip_flask:1",
    "take:gem:1", "take:haem_flask:1", "take:hand_spool:1", "take:hive_band:1", "take:hoard", "take:hollow_gel:1",
    "take:home_gel:1", "take:hush_resin:1", "take:hush_resin:4", "take:ichor_vial:n", "take:lumen_cell:1",
    "take:lumen_cell:n", "take:mimic_reel:1", "take:salt:1", "take:serum_vial:n", "take:splint:1", "take:tray",
    "take:voice_reed:1")
DECIDED_NEVER = ("kneel", "probe", "throat", "neck", "mouth", "feeler", "finger", "strip", "tickle", "grab", "grope",
                 "burn", "brand", "sear", "scar", "mark", "glyph", "needle", "pierc", "prick", "bleed", "blood", "pain",
                 "hurt")


def check(ok, what):
    print(("ok   " if ok else "FAIL ") + what)
    if not ok:
        FAILS.append(what)
    return ok


def guarded(fn):
    """A section that fails as a whole (an exception) is one FAIL, not a crash."""
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s ran (%s: %s)" % (fn.__name__, type(e).__name__, e))
    run.__name__ = fn.__name__
    return run


def refused(fields, what, needle=None):
    """_K(**fields) raises ValueError (naming `needle` when given)."""
    try:
        K._K(**fields)
    except ValueError as e:
        return check(needle is None or needle in str(e), "refused: %s (%s)" % (what, str(e)[:110]))
    return check(False, "refused: %s - it was accepted" % what)


# the time bounds, as shares of processor()'s fixed work: on an idle machine 1.5 s for R-11's fixture hives and 3 s for all of
# it (economy_minds.md 4.6), the game's imports apart: those grow with every kind whose class and panel are written
R11_SHARE, SUITE_SHARE = 90, 175


def processor(fn):
    """(processor seconds of fn(), the same as a share of a fixed piece of work done here just before and after): a machine
    busy with other suites runs everything in up to twice the processor time, the fixed work too, so a bound on the share
    fails for slower code and never for a busy machine."""
    def fixed():
        t = time.process_time()
        rows = [{"k": "k%d" % i, "v": float(i), "st": {"a": i, "b": [i, i + 1]}} for i in range(6000)]
        n = 0
        for r in range(4):
            for i, d in enumerate(rows):
                d["v"] = d.get("v", 0.0) * 0.5 + (d["st"]["a"] * 7 + r) % 11
                n += d["v"] > 5.0
            rows.sort(key=lambda d: d["v"])
            n += len(json.dumps(rows[:1500])) + len(copy.deepcopy(rows[:300]))
        return time.process_time() - t
    a = [fixed(), fixed()]
    t0 = time.process_time()
    fn()
    dt = time.process_time() - t0
    a += [fixed(), fixed()]
    return dt, dt / max(1e-6, sum(a) / 4)


def fixture():
    spec = importlib.util.spec_from_file_location("cantor_v1", os.path.join(ROOT, "tests", "fixtures", "cantor_v1.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def raw_row(k):
    spec = importlib.util.spec_from_file_location("kspec_" + k, os.path.join(ROOT, "sentient", "hollow", "kspec", k + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return copy.deepcopy(m.ROW)


def stub(**over):
    """A minimal stub row (what WP-31 writes for a factory kind: live False)."""
    r = dict(key="testkind", name="Test Kind", noun="the test kind", describe="", gen=(2,), tier="A", module="dev_testkind",
             deck=(1,), hall=("hub",), block={"id": 600, "label": "Test Kind", "shape": "cube", "rgb": (1, 2, 3), "light": 4},
             slots=2, holds=True, capacity=True, pose=("testkind", "testkind"), st={"on": 0})
    r.update(over)
    return r


@contextlib.contextmanager
def lives(on=()):
    """The registry with v1's 14 kinds and the later kinds `on` live - whatever the rows say today - so what a check
    says of a hive's kinds holds before and after a kind's package sets its row live."""
    was = {k: K.SPECS[k]["live"] for k in LATER}
    try:
        for k in LATER:
            K.SPECS[k]["live"] = k in on
        yield
    finally:
        for k, v in was.items():
            K.SPECS[k]["live"] = v


def v1_alone(fn):
    """The section runs over v1's 14 live kinds: exact answers, whichever later kinds are live."""
    def run(*a, **kw):
        with lives():
            return fn(*a, **kw)
    run.__name__ = fn.__name__
    return run


# ====================================================================== shared numbers
@guarded
def shared_numbers():
    import sentient.hollow as HL
    from sentient.hollow import devices as D
    from sentient.life.memory import GAME_HOUR
    check(K.GAME_HOUR == GAME_HOUR, "GAME_HOUR is the game's (%s)" % GAME_HOUR)
    check(K.DOCTRINES == HL.DOCTRINES, "the doctrines are the hive's")
    check(K.VERB_CLASSES == D.VERB_CLASSES and K.HIVE_VERB == D.HIVE_VERB, "the verb classes are the guard's")
    check(set(K.CASTES) == set(HL.CASTES), "the castes are the hive's")
    check(K.VITALS == tuple(D.FLOOR), "the vitals are the vital floor's (%s)" % ", ".join(K.VITALS))
    text = open(os.path.join(ROOT, "docs", "hollow.md"), encoding="utf-8").read()
    m = re.search(r"`hold\.m` \(mode\) drives the head, eyes and struggle:(.*?)Unknown modes", text, re.S)
    doc = tuple(w.strip(" .\n") for w in m.group(1).replace("\n", " ").split(",")) if m else ()
    check(K.DOC_MODES == doc, "the 32 documented hold.m modes are docs/hollow.md's (%d)" % len(doc))
    check(set(K.FACTORY_KEYS) == set(FACTORY) and len(K.FACTORY_KEYS) == len(set(FACTORY)) == 33 and
          not set(FACTORY) & set(V1_KINDS), "the 33 factory keys are distinct and new")
    check(K.WORKS_KEYS == WORKS and len(set(WORKS)) == 9 and not set(WORKS) & set(V1_KINDS + FACTORY),
          "the Works' nine keys are distinct and new, in a tuple of their own")


# ====================================================================== R-3: every row validates
@guarded
def rows_validate():
    check(K.BLOCK_ORDER == ALL_KINDS, "kspec.KINDS: the 14 v1 kinds, the factory's 33 in the selection's order, the Works' nine")
    check(set(K.SPECS) == set(ALL_KINDS) and len(K.SPECS) == 56, "SPECS holds the 56 rows")
    for k in V1_KINDS:
        raw = raw_row(k)
        row = K._K(**raw)
        check(row == K.SPECS[k], "%s: its row validates strictly (live) and is what SPECS holds" % k)
        check(raw.get("live") is True and all(f in raw for f in K.STRICT), "%s: live, every strict field declared" % k)
        if row["holds"]:
            check(all(f in raw for f in K.STRICT_HOLDING), "%s: every field a holding kind needs declared" % k)
            check(row["body"]["conscious_floor"] == 0.0 and row["body"]["posture"] in K.POSTURES,
                  "%s: conscious_floor 0, posture %s" % (k, row["body"]["posture"]))
            check(row["verbs"].get("free") == "release" and row["session"] and row["mind"], "%s: free, session, mind" % k)
        else:
            check(row["slots"] == 0 and not row["capacity"] and row["body"] is None and row["mind"] is None,
                  "%s: a fixture: no slots, capacity, body or mind" % k)
        for v, c in list(row["verbs"].items()):
            check(c in K.CLASSES, "%s: verb %s's class %s is known" % (k, v, c))
    check(all(K.SPECS[k]["block"]["id"] == 471 + i for i, k in enumerate(K.BLOCK_ORDER[:47])) and
          [K.SPECS[k]["block"]["id"] for k in K.BLOCK_ORDER[47:]] == list(range(519, 528)),
          "block ids 471-517 in KINDS order, and 519-527 the Works' (518 is the console socket's)")
    # the factory's and the Works': a stub declares what a stub must and its `live`, a live row every field; SPECS holds what _K
    # made of it (the verbs and effects of a kind with a controls table are that table's: panel.compile_controls writes them in)
    compiled = ("verbs", "effects")
    for k in LATER:
        raw = raw_row(k)
        row, got = K._K(**raw), K.SPECS[k]
        need = K.STRICT + (K.STRICT_HOLDING if raw["holds"] else ()) if raw.get("live") else K.LENIENT
        miss = [f for f in need + ("live", "alien") if f not in raw]
        bad = [f for f in row if f not in compiled and row[f] != got[f]] + ["no %s" % f for f in miss]
        bad += ["verb %s: %s, its controls say %s" % (v, c, got["verbs"].get(v)) for v, c in row["verbs"].items()
                if got["verbs"].get(v) != c]
        bad += ["a %s row" % ("live" if got["live"] else "stub")] if got["live"] is not (raw.get("live") is True) else []
        check(not bad, "%s: its row validates (%s) and is what SPECS holds (%s)"
              % (k, "live, strictly" if row["live"] else "a stub, leniently", "; ".join(bad[:4]) or "every field"))


# ====================================================================== the id pin (audit 3.2)
@guarded
def block_pin():
    from sentient.world import blocks as B
    pin = json.load(open(os.path.join(ROOT, "tests", "data", "block_ids_v1.json"), encoding="utf-8"))
    ids = pin["ids"]
    check(pin["count"] == 485 and len(ids) == 485 and sorted(ids.values()) == list(range(485)),
          "the pin holds the 485 ids 0..484, one name each")
    check(len(B.BLOCKS) >= 485, "the registry keeps at least the 485 (%d)" % len(B.BLOCKS))
    moved = [n for n, i in ids.items() if i >= len(B.BLOCKS) or B.BLOCKS[i]["name"] != n or B.BY_NAME[n]["id"] != i]
    check(not moved, "every one of the 485 blocks keeps its id (%s)" % (", ".join(moved[:5]) or "all"))
    new = ["hdev_" + k for k in FACTORY] + ["hollow_socket"]
    moved = [n for i, n in enumerate(new, 485) if i >= len(B.BLOCKS) or B.BLOCKS[i]["name"] != n or B.BY_NAME[n]["id"] != i]
    check(not moved and len(B.BLOCKS) >= 519 and len({b["name"] for b in B.BLOCKS}) == len(B.BLOCKS),
          "the factory's 34 after them: 485-517 the 33 anchors in the selection's order, 518 the console socket (%s; %d "
          "blocks in all)" % (", ".join(moved[:5]) or "every one", len(B.BLOCKS)))
    moved = [n for i, n in enumerate(["hdev_" + k for k in WORKS], 519) if i >= len(B.BLOCKS) or B.BLOCKS[i]["name"] != n
             or B.bid(n) != i]
    check(not moved and len(B.BLOCKS) >= 528, "the Works' nine anchors after the socket: 519-527, found by name (%s)"
          % (", ".join(moved) or "every one"))
    from sentient.sim import explorers as EX            # (a block's tags are read all over the game: "litter" is a wood's floor)
    plants = sorted(k for k, b in B.HOLLOW_DEVICE.items() if b in EX.PLANTS)
    check(not plants and len(EX.PLANTS) > 10, "no device's anchor is a plant to an explorer (%s)"
          % (plants or "none of the %d" % len(B.HOLLOW_DEVICE)))
    so = B.BY_NAME.get("hollow_socket") or {}
    check(so.get("furniture") == "hdev" and so.get("shape") == "stool" and so.get("id") == B.HOLLOW_SOCKET
          and B.HOLLOW_SOCKET not in B.HOLLOW_DEVICE.values() and B.HOLLOW_SOCKET not in B.DEVICE_KIND
          and so.get("hardness") == B.BY_NAME["hdev_frame"]["hardness"],
          "the console socket is part of a device (hdev), no device kind of its own, as hard to break as an anchor")
    for k in ALL_KINDS:
        b, r = B.BY_NAME.get("hdev_" + k), K.SPECS[k]["block"]
        check(b is not None and B.HOLLOW_DEVICE[k] == r["id"] == b["id"] and b["label"] == r["label"] and
              b["shape"] == r["shape"] and tuple(b["color"]) == tuple(r["rgb"]) and b["light"] == r["light"],
              "%s: the anchor block is the row's (%s, %s, %s)" % (k, r["id"], r["label"], r["shape"]))


# ====================================================================== the validator refuses
@guarded
def validator_refusals():
    base = raw_row("frame")
    ok = K._K(**base)
    check(ok["key"] == "frame", "the frame's raw row validates")
    refused(dict(base, colour="red"), "an unknown field", "unknown field")
    refused(dict(base, place={"counts": (4, 6, 8), "plus": {"harvest": 2}}), "a `place` row (integration N-16: counts "
            "live in the generator's table, hive2/table.py, never in a KindSpec)", "unknown field")
    refused(dict(base, counts=(4, 6, 8)), "a `counts` field", "unknown field")
    for path in ("med.nonsense", "body.soul", "dev.st", "hive.line.nonsense", "dev.tray.gold", "foo.bar", "hive.stock.parts",
                 "med.grade", "Med.hb", "dev.st.a.b"):
        refused(dict(base, entry=[[path, "<", 1.0]]), "an unknown DSL path %r" % path, "path")
    refused(dict(base, exit=[([["med.plasma", "~", 0.5]], ("cradle",), "drained")]), "an unknown DSL op", "op")
    refused(dict(base, exit=[([["med.plasma", ">=", "much"]], ("cradle",), "drained")]), "an ordered op on a word")
    refused(dict(base, entry=[["med.voice", "is", 1]]), "'is' with a number")
    refused(dict(base, entry=[["hive.doctrine", "in", "labor"]]), "'in' without a list")
    refused(dict(base, entry={"any": []}), "an empty any")
    refused(dict(base, entry=[[["med.hb", "<", 1]]]), "a rule nested without 'any'")
    refused(dict(base, makes={"gold": 1.0}), "an unknown resource (makes)", "resource")
    refused(dict(base, eats={"plasma": 1.0}), "an unknown resource (eats)", "resource")
    refused(dict(base, tray={"pearls": 2}), "an unknown resource (tray)", "resource")
    refused(dict(base, session={"kind": "session", "cap_vol": {"blood": 1.0}}), "an unknown volume cap")
    refused(dict(base, verbs={"free": "release", "halt": "sabotage", "pump": "harm"}), "a verb class outside the classes",
            "harm")
    refused(dict(base, verbs={"free": "release", "halt": "player"}), "the class 'player'")
    check(K._K(**dict(base, verbs={"free": "release", "halt": "sabotage", "restart": "hive"}))["verbs"]["restart"] == "hive",
          "the hive's own class is accepted")
    refused(dict(base, effects={"halt": "explode"}), "an unknown effect key", "effect")
    refused(dict(base, effects={"halt": "stop", "gem": "take:gem:1"}), "an effect for an undeclared verb", "undeclared")
    refused(dict(base, effects={"halt": "line_zero:sap@moon:2"}), "a line_zero at no place")
    refused(dict(base, effects={"halt": "lockout:inf"}), "an effect amount that is not finite")
    for key in ("take:serum_vial:N", "take:serum_vial:0", "take:serum_vial:-1", "take:serum_vial:1.5", "take::n",
                "take:Serum:n", "take:serum_vial", "take:serum_vial:n:2"):
        refused(dict(base, effects={"halt": key}), "the effect key %r" % key, "effect")
    bad = []
    for key in EFFECTS_2_2:
        try:
            K.check_effect("integration 2.2", key)
        except ValueError:
            bad.append(key)
    check(not bad, "every effect key integration 2.2 writes is accepted (%d keys; take:<item>:n - every unit ready - "
          "included) (%s)" % (len(EFFECTS_2_2), bad or "none refused"))
    refused(dict(base, entry=[["ah.a.b", ">", 1]]), "a nested path in an open namespace", "path")
    refused(dict(base, entry=[["hive.doctrine", "==", {"x": 1}]]), "a clause comparing with a dict")
    refused(dict(base, entry=[["hive.doctrine", "in", ["labor", float("nan")]]]), "a list holding NaN")
    refused(dict(base, v2={"session": None}), "a v2 override that drops a holding kind's session", "session")
    body = dict(base["body"])
    refused(dict(base, body=dict(body, conscious_floor=0.2)), "conscious_floor 0.2", "conscious_floor")
    refused(dict(base, body=dict(body, conscious_floor=float("nan"))), "conscious_floor NaN", "conscious_floor")
    refused(dict(base, body=dict(body, posture="kneeling")), "a posture outside the neutral list", "kneeling")
    refused(dict(base, body={k: v for k, v in body.items() if k != "posture"}), "a live holding body without its posture")
    refused(dict(base, body=dict(body, touches=(("l_forearm", "pain", 1.5),))), "a touch past 1")
    refused(dict(base, body=dict(body, temp_band=(38.0, 37.0))), "a temperature band upside down")
    refused(dict(base, slots=2, pose=("frame",)), "slots != len(pose)", "one pose a slot")
    refused(dict(base, pose=None), "a holding kind without a pose")
    refused(dict(base, holds=False, slots=0, capacity=False), "a live fixture with a body, session and mind")
    refused(dict(base, block=dict(base["block"], shape="sphere")), "an unknown block shape")
    refused(dict(base, block=dict(base["block"], rgb=(300, 0, 0))), "an rgb past 255")
    refused(dict(base, deck=(4,)), "a fourth deck")
    refused(dict(base, tier="D"), "an unknown tier")
    refused(dict(base, gen=(3,)), "an unknown generator")
    refused(dict(base, chores=[dict(base["chores"][0], caste=("overseer",))]), "an unknown caste")
    refused(dict(base, chores=[base["chores"][0], base["chores"][0]]), "a job declared twice", "twice")
    refused(dict(base, chores=[dict(base["chores"][0], score={"drone": (0.8, 0.3)})]),
            "a chore's own score for a caste it does not name")
    refused(dict(base, chores=[dict(base["chores"][0], score={"wright": (0.8,)})]), "a chore's score that is not a pair")
    check(K._K(**dict(base, chores=[dict(base["chores"][0], score={"wright": (0.8, 0.3)})]))["chores"][0]["score"] ==
          {"wright": (0.8, 0.3)}, "a chore's own score for one of its castes is accepted")
    refused(dict(base, chores=[dict(base["chores"][0], when=[["dev.st.glow", "is", True]])]),
            "a chore reading a tile key the row does not publish", "glow")
    refused(dict(base, mind=dict(base["mind"], will={"sulk": "sulk"})), "a will mode that is not a mode")
    refused(dict(base, mind=dict(base["mind"], hm={"count": "kneel"})), "a hold.m outside the 32 documented")
    refused(dict(base, mind=dict(base["mind"], reads={"sulk": "nothing"})), "a reads flag that is not a will flag")
    refused(dict(base, exit=[([["med.plasma", ">=", 0.55]], ("cradle", "@wants"), "drained")]), "'@wants' not leading")
    refused(dict(base, v2={"key": "other"}), "a v2 override of the key", "cannot be overridden")
    refused(dict(base, v2={"entry": [["med.nonsense", "<", 1]]}), "a v2 override with an unknown path", "path")
    refused(dict(base, recovery={"treats": ("sorrow",), "prio": 1}), "a recovery need that is not a need")
    refused({k: v for k, v in base.items() if k != "session"}, "a live holding row without a session", "session")
    refused({k: v for k, v in base.items() if k != "distressing"}, "a live row without `distressing` (D8)", "distressing")
    # the lenient mode: a stub gives identity, placement, block, slots, pose, tier and st - and nothing is assumed
    s = K._K(**stub())
    check(s["live"] is False and s["session"] is None and s["verbs"] == {} and s["label"] == "Test Kind",
          "a stub validates leniently (live False, defaults filled, label = name)")
    refused({k: v for k, v in stub().items() if k != "st"}, "a stub without st", "st")
    refused({k: v for k, v in stub().items() if k != "pose"}, "a stub without its pose", "pose")
    refused(stub(pose=("testkind",)), "a stub's pose tuple one short", "one pose a slot")
    refused(stub(colour=1), "a stub's unknown field", "unknown field")
    refused(stub(v2={"draw": 0.1}), "a v2 override on a factory-only kind", "gen")
    refused(stub(live=True), "a stub row marked live (the strict mode)")
    refused(stub(live=True, **{f: raw_row("frame")[f] for f in K.STRICT + K.STRICT_HOLDING
                               if f not in stub() and f not in ("live",)}), "a live factory kind without its alien name",
            "alien")


# ====================================================================== what a mind's row may say
@guarded
def mind_refusals():
    """What a mind's row may say (WP KITW): whatever would cost her a second, or do nothing at all, is refused at load,
    naming the kind and the key."""
    import sentient.life.mind as LM
    from sentient.hollow import captive_mind as CM
    base = raw_row("frame")
    mind = dict(base["mind"], events={}, will={}, reads={}, readers={}, bg={}, words={}, hm={}, spec={}, lines=("enter",),
                branch=None, modes=("endure", "watch", "press"))
    mind["class"] = {}
    spec = {"press": (0.3, 0.1, 1.0, (10.0, 16.0), "down", None)}
    hm = {"press": "resist"}
    good = ("watch", 3.0, "%s.chime", [("fear", 0.1, "it chimed")], ("It fell 5 %% while I sat in %(noun)s", -0.4, 0.5))

    def row(**kw):
        return dict(base, mind=dict(mind, **dict({"spec": spec, "hm": hm}, **kw)))

    def ev(**kw):
        e = dict(zip(("mode", "secs", "line", "feel", "memory"), good), **kw)
        return row(events={"chime": tuple(e[k] for k in ("mode", "secs", "line", "feel", "memory"))})
    check(K._K(**ev())["mind"]["events"]["chime"][4][0] == good[4][0], "a mind's row with its own mode and event validates")
    for text in ("It fell by 5 % of itself", "It fell to 5 % and listened", "I was in %s", "%(name)s was here", "100%"):
        refused(ev(memory=(text, -0.4, 0.5)), "a bare %% in a memory (%r)" % text, "frame.mind.events.chime.memory")
    refused(ev(line="%s.%s"), "a line key with two %s", "frame.mind.events.chime.line")
    refused(ev(line="a.5%"), "a line key with a bare %", "frame.mind.events.chime.line")
    refused(ev(feel=[("dread", 0.2)]), "an emotion the mind has not", "dread")
    refused(ev(mode="kneel"), "an event's mode that shows nothing", "kneel")
    refused(ev(mode="flinch"), "an event's mode without signs", "flinch")
    refused(ev(mode="talk"), "an event's mode named talk", "the framework's own")
    for own in ("talk", "limp"):
        refused(row(modes=("endure", own), spec={}, hm={}), "a mode named %s" % own, "the framework's own")
    refused(row(spec={}, hm={}), "a mode without signs", "press")
    refused(row(spec={"press": spec["press"][:4] + ("sideways", None)}), "an unknown gaze", "gaze")
    refused(row(spec={"press": spec["press"][:5] + ("yodel",)}), "an unknown shout", "shout")
    # the names the validator keeps are the ones the mind reads
    check(K.MIND_SIGNS == {m: r[0] for m, r in CM.SPEC.items() if m not in K.MIND_OWN},
          "the validator's shared modes and their signs are captive_mind.SPEC's (%d)" % len(K.MIND_SIGNS))
    used = {r[5] for r in list(CM.SPEC.values()) + list(CM.KSPEC.values())} - {None}
    calls = {r[6] for r in list(CM.SPEC.values()) + list(CM.KSPEC.values())} - {None}
    check(used <= set(K.MIND_GAZES) and calls <= set(K.MIND_SHOUTS), "... and so are its gazes and shouts (%s; %s)"
          % (sorted(used), sorted(calls)))
    check(all(f[0] in LM.EMOTIONS for e in list(CM.EVENTS.values()) + list(CM.KEVENTS.values()) for f in e[3]),
          "every feeling of every event is one of the mind's emotions")
    check(set(K.MIND_FEELINGS) == set(LM.EMOTIONS) - {"attraction"} and len(K.MIND_FEELINGS) == len(set(K.MIND_FEELINGS)),
          "the feelings a row may name are the mind's emotions less one no machine of the hive may stir (%s)"
          % sorted(set(K.MIND_FEELINGS) ^ set(LM.EMOTIONS)))
    refused(ev(feel=[("attraction", 0.2)]), "the feeling left out on purpose", "attraction")


# ====================================================================== the DSL
@guarded
def dsl_semantics():
    T = K.test
    c = K.context(med={"plasma": 0.6}, dev={"st": {"on": False}, "occ": ["n1", None]}, hive={"power": 0.5})
    check(T([["med.plasma", ">=", 0.55]], c) and not T([["med.plasma", "<", 0.55]], c), "a clause compares her med")
    check(T([["med.bone", ">", 0.85], ["med.tone", "==", 0.8], ["med.hb", "==", 0.0]], c), "missing med reads its default")
    check(T([["med.plasma", ">=", 0.55], ["dev.st.on", "==", False], ["dev.occ", "==", 1]], c), "clauses AND")
    check(T({"any": [[["med.plasma", "<", 0.1]], [["hive.power", "<", 0.6]]]}, c), "'any' ORs rules")
    check(T(None, c) and T([], c), "None and [] always hold")
    cb = K.context(dev={"st": {"on": 0, "jam": 1, "gk": None}, "occ": ["n1"]})
    check(not T([["dev.st.on", "==", False]], cb) and T([["dev.st.on", "==", 0]], cb) and
          not T([["dev.st.jam", "==", True]], cb) and T([["dev.st.jam", "is", True]], cb) and
          not T([["dev.st.gk", "==", False]], cb) and not T([["dev.st.on", "in", [False, None]]], cb) and
          T([["dev.st.on", "not in", [False]]], cb) and T([["dev.st.on", "!=", False]], cb) and
          T([["dev.st.on", "==", False]], K.context(dev={"st": {"on": False}})),
          "== != in and 'not in' compare as JSON: a bool equals only a bool (st.on == False is v1's `is False`); "
          "'is' is truthiness")
    check(not T([["body.blood_loss", "<", 9]], c) and not T([["mind.fear", ">=", 0]], c),
          "out of the world (no body, no mind) a body or feeling clause is False, whatever its op")
    cw = dict(c, body={"blood_loss": 0.2, "parts": {"head": {"pain": 0.5, "bleed": 0.0}, "l_hand": {"bleed": 0.3, "frac": True}}},
              mind={"fear": 0.7})
    check(T([["body.blood_loss", "<", 0.3], ["body.head_pain", ">=", 0.5], ["body.bleeding", ">", 0.2],
             ["body.fracture", "is", True], ["mind.fear", ">", 0.6], ["body.energy", "==", 1.0]], cw),
          "in the world: her body (with the derived bleeding, head pain and fracture) and her feelings")
    junk = K.context(med={"plasma": float("nan"), "bone": "brittle", "strain": None})
    check(T([["med.plasma", "<", 0.1], ["med.bone", ">", 0.9], ["med.strain", "<", 0.1]], junk),
          "junk (NaN, a word, None) reads as the documented default in an ordered comparison")
    rng_a, rng_b = random.Random(5), random.Random(5)
    r1 = T([["med.plasma", "<", 0.0], ["roll", "<", 0.5]], K.context(med={}, rng=rng_a))
    check(r1 is False and rng_a.random() == rng_b.random(), "a clause after a failed one is never evaluated: no roll drawn")
    T([["roll", "<", 2.0]], K.context(rng=rng_a))
    rng_b.random()
    check(rng_a.random() == rng_b.random(), "a roll draws exactly one number")
    check(not T([["roll", "<", 0.99]], K.context()), "no rng: nothing is rolled under")
    rest = K.context(med={"plasma": 0.0, "bone": 1.0, "strain": 0.0, "hoarse": 0.0, "hush": 0.1})
    rule = K.REST_MARKS["recovered"]
    check(not T(rule, rest) and T(rule, dict(rest, waive=("med.hush",))), "a waived path's clause holds (F-11)")
    now = 1000.0 * K.GAME_HOUR
    m = {"draw_t": now - 30 * K.GAME_HOUR, "calls": {"a": 0.2, "b": 0.5}, "memgap": ["t1", "t2"],
         "mob": {"t": now - 24 * K.GAME_HOUR, "last": now - 3 * K.GAME_DAY}, "dose": {"n": 2, "t": now - 72 * K.GAME_HOUR},
         "grade": {"nerve": 0.9}}
    cm = K.context(med=m, now=now)
    check(T([["med.draw_h", ">=", 24], ["med.draw_h", "<", 31], ["med.calls", "==", 0.5], ["med.memgap", "==", 2],
             ["med.marrow", ">", 0.49], ["med.marrow", "<", 0.51], ["med.mob.days", ">", 2.99], ["med.dose.n", "==", 2],
             ["med.dose.h", ">=", 72], ["med.grade.nerve", ">", 0.8], ["med.grade.mind", "==", 0.5]], cm),
          "the derived med paths (hours since a draw, the strongest call, marrow, days since a cycle, grades)")
    check(T([["med.draw_h", ">", 1e8]], K.context(med={})), "never drawn: a long time since")
    hv = {"eco": {"line": {"torque": 0.4, "nerve": [0.1, 0.6, 0.9]}, "stock": {"haem": 3.0},
                  "power": {"bank": [0.9, 0.3, 0.7], "band": ["full", "shed", "dim"]}, "growth": {"walls": [1, 2]}},
          "lumen": 7}
    d2 = {"deck": 2, "occ": [None, "n", "m"], "slots": 3, "sab": {"halt": {}}, "svc_t": now - 50 * K.GAME_HOUR,
          "tray": {"haem": 2}}
    ch = K.context(hive=hv, dev=d2, now=now)
    check(T([["hive.line.torque", "==", 0.4], ["hive.line.nerve", "==", 0.6], ["hive.stock.haem", "==", 3.0],
             ["hive.stock.lumen", "==", 7], ["hive.pw", "==", 0.3], ["hive.band", "==", 2], ["hive.walls", "==", 2],
             ["dev.occ", "==", 2], ["dev.free", "==", 1], ["dev.sab", "is", True], ["dev.svc_h", ">=", 48],
             ["dev.tray.haem", "==", 2], ["dev.tray.ichor", "==", 0]], ch),
          "the hive's lines (per deck at the device's deck), stocks, banks and bands; the device's derived fields")
    hd = {"eco": {"line": {"nerve": [0.1, 0.6, 0.9]}, "power": {"bank": [0.2, 0.5, 0.8], "band": ["dim", "shed", "full"]}}}
    bad = []
    for deck, i in ((1, 0), (2, 1), (3, 2), (9, 2), (-3, 0), (0, 0), (None, 0), ("x", 0), (True, 0), (float("inf"), 0),
                    (float("-inf"), 0), (float("nan"), 0), (1e308 * 10, 0)):
        rule = [["hive.pw", "==", hd["eco"]["power"]["bank"][i]], ["hive.band", "==", K.BANDS.index(hd["eco"]["power"]["band"][i])],
                ["hive.line.nerve", "==", hd["eco"]["line"]["nerve"][i]]]
        cx = K.context(hive=hd, dev={"deck": deck})
        try:
            if not (K.deck_index({"deck": deck}) == i and T(rule, cx) and K.compile_rule(rule)(cx)):
                bad.append(deck)
        except Exception as e:
            bad.append((deck, type(e).__name__))
    check(not bad, "the device's deck (F-7): 1-3 its own, anything else - missing, a word, NaN, an infinity a save can "
          "hold - deck 1, never an error (hive.pw, hive.band, hive.line.*; test and compile_rule) (%s)" % (bad or "13 decks"))
    try:
        T([["med.nonsense", "<", 1]], c)
        check(False, "test() refuses an unknown path")
    except ValueError:
        check(True, "test() refuses an unknown path")
    bad = []
    for junk in ([["med.plasma", "<"]], [["med.plasma", "<", {1, 2}]], [["med.plasma", "<", float("nan")]], "x", 5,
                 {"any": "x"}, [["med.plasma", "~", 1]]):
        try:
            K.compile_rule(junk)
            bad.append(junk)
        except ValueError:
            pass
        except Exception as e:
            bad.append((junk, type(e).__name__))
    check(not bad, "compile_rule refuses a malformed rule with a ValueError (%s)" % (bad or "every one"))


def _rand_value(rng, op):
    if op in ("<", "<=", ">", ">="):
        return rng.choice((0, 1, 2, 0.5, 0.12, 0.85, 24, 1e9, -1.0, rng.uniform(-1.0, 2.0)))
    if op == "is":
        return rng.random() < 0.5
    pool = (True, False, None, 0, 1, 0.5, 0.0, "labor", "harvest", "x", 2)
    if op in ("in", "not in"):
        return [rng.choice(pool) for _ in range(rng.randint(0, 3))]
    return rng.choice(pool)


_POOL = ("med.plasma", "med.bone", "med.hush", "med.voice", "med.mark", "med.hb", "med.tone", "med.draw_h", "med.calls",
         "med.marrow", "med.memgap", "med.dose.n", "med.dose.bar", "med.dose.h", "med.mob.days", "med.grade.nerve",
         "body.blood_loss", "body.consciousness", "body.energy", "body.bleeding", "body.head_pain", "body.fracture",
         "mind.fear", "ah.drawn", "ah.ease", "dev.on", "dev.jam", "dev.occ", "dev.free", "dev.sab", "dev.svc_h", "dev.mask",
         "dev.st.on", "dev.st.tray", "dev.proc.stopped", "dev.p.pumps", "dev.tray.haem", "hive.alarm", "hive.power",
         "hive.lumen", "hive.doctrine", "hive.pw", "hive.band", "hive.walls", "hive.line.torque", "hive.line.nerve",
         "hive.stock.lumen", "hive.stock.haem", "taken.read", "idx.read", "notes.strike", "ledger.hb", "ledger.g.nerve",
         "held_h", "now", "roll")


def _rand_rule(rng, depth=0):
    if depth < 2 and rng.random() < 0.15:
        return {"any": [_rand_rule(rng, depth + 1) for _ in range(rng.randint(1, 3))]}
    out = []
    for _ in range(rng.randint(0, 4)):
        if depth < 2 and rng.random() < 0.12:
            out.append({"any": [_rand_rule(rng, depth + 1) for _ in range(rng.randint(1, 2))]})
        else:
            op = rng.choice(K.OPS)
            out.append([rng.choice(_POOL), op, _rand_value(rng, op)])
    return out


def _junk(rng):
    return rng.choice((0.0, 0.3, 0.6, 0.9, 1.0, float("nan"), None, "x", True, False, 2, rng.uniform(0, 1)))


def _rand_ctx(rng):
    def maybe(p, v):
        return v if rng.random() < p else None
    med = {k: _junk(rng) for k in ("plasma", "bone", "hush", "voice", "mark", "hb", "tone") if rng.random() < 0.6}
    if rng.random() < 0.5:
        med.update(draw_t=rng.uniform(0, 5000), calls={"a": _junk(rng)}, memgap=["t"] * rng.randint(0, 3),
                   mob={"t": rng.uniform(0, 5000), "last": rng.uniform(0, 5000)}, dose={"n": rng.randint(0, 3), "bar": _junk(rng),
                                                                                       "t": rng.uniform(0, 5000)},
                   grade={"nerve": _junk(rng)})
    body = maybe(0.6, {"blood_loss": _junk(rng), "consciousness": _junk(rng), "energy": _junk(rng),
                       "parts": {"head": {"pain": _junk(rng), "bleed": rng.random()}, "l_hand": {"frac": rng.random() < 0.3}}})
    dev = maybe(0.85, {"on": _junk(rng), "jam": _junk(rng), "occ": [rng.choice(("n1", None)) for _ in range(3)], "slots": 3,
                       "deck": rng.choice((0, 1, 2, 3, None, "x", float("inf"), float("nan"))),
                       "sab": rng.choice(({}, {"halt": 1}, None)),
                       "svc_t": maybe(0.5, rng.uniform(0, 5000)), "mask": rng.choice((None, "m1")),
                       "st": {"on": _junk(rng), "tray": _junk(rng)}, "proc": {"stopped": _junk(rng)}, "p": {"pumps": _junk(rng)},
                       "tray": {"haem": rng.randint(0, 4)}})
    hive = maybe(0.85, {"alarm": _junk(rng), "power": _junk(rng), "lumen": rng.randint(0, 20),
                        "doctrine": rng.choice(K.DOCTRINES + (None,)),
                        "eco": {"line": {"torque": _junk(rng), "nerve": [rng.random(), rng.random(), rng.random()]},
                                "stock": {"haem": _junk(rng)}, "power": {"bank": [rng.random()] * 3,
                                                                       "band": [rng.choice(K.BANDS)] * 3},
                                "growth": {"walls": [1] * rng.randint(0, 2)}}})
    return {"med": med if rng.random() < 0.9 else None, "body": body, "mind": maybe(0.5, {"fear": _junk(rng)}),
            "ah": maybe(0.6, {"drawn": _junk(rng), "ease": rng.choice((None, "blood", 0))}), "dev": dev, "hive": hive,
            "taken": maybe(0.5, {"read": _junk(rng)}), "idx": maybe(0.5, {"read": _junk(rng)}),
            "notes": maybe(0.5, {"strike": _junk(rng)}), "ledger": maybe(0.5, {"hb": _junk(rng), "g": {"nerve": _junk(rng)}}),
            "held_h": _junk(rng), "now": rng.uniform(0, 6000), "waive": maybe(0.2, tuple(rng.sample(_POOL, 3)))}


@guarded
def compiled_equals_test(seed):
    rng = random.Random(seed)
    n, diff, true = 2000, 0, 0
    t0 = time.time()
    for i in range(n):
        rule = _rand_rule(rng)
        ctx = _rand_ctx(rng)
        s = rng.randrange(1 << 30)
        c1, c2 = dict(ctx, rng=random.Random(s)), dict(ctx, rng=random.Random(s))
        a = K.compile_rule(rule)(c1)
        b = K.test(rule, c2)
        same_draws = c1["rng"].random() == c2["rng"].random()
        if a != b or not same_draws:
            diff += 1
            if diff <= 3:
                print("     differs: %r -> compiled %r, test %r, draws %s" % (rule, a, b, same_draws))
        true += bool(b)
    check(diff == 0, "compile_rule(rule)(ctx) == test(rule, ctx) on %d seeded rules and contexts, the same random draws "
          "(%d hold; %.2f s)" % (n, true, time.time() - t0))
    check(0.15 * n < true < 0.85 * n, "the seeded rules hold and fail both (%d of %d hold)" % (true, n))
    r = [["med.plasma", "<", 0.5], {"any": [[["hive.power", ">", 0.2]], [["roll", "<", 0.3]]]}]
    check(K.compile_rule(r) is K.compile_rule(json.loads(json.dumps(r))), "compiled once: the same closure for the same rule")


# ====================================================================== today's values
def _reads_flag(kind, flag, fn):
    """R-5: the function a kind's row names as a will flag's reader ("Class.method" or a function of its module) reads it:
    ah.get("<flag>" or kindspec.will(ah, "<flag>"."""
    o = sys.modules["sentient.hollow." + K.SPECS[kind]["module"]]
    for part in fn.split("."):
        o = getattr(o, part, None)
    return callable(o) and bool(re.search(r"""(ah\.get\(|will\(\s*\w+,\s*)["']%s["']""" % re.escape(flag), inspect.getsource(o)))


@guarded
def todays_values():
    from sentient.hollow import devices as D
    from sentient.hollow import captive_mind as CM
    from sentient.hollow import captive_lines as CL
    attrs = ("label", "noun", "describe", "slots", "pose", "free_label", "free_s", "holds", "capacity", "draw", "passage",
             "verbs", "harsh", "touches")
    body = ("fed", "warmth", "exertion", "stasis", "conscious_floor")
    for k in V1_KINDS:
        o, r = D.KINDS[k], K.SPECS[k]
        bad = []
        for a in attrs:
            want = getattr(o, a)
            got = r["body"]["touches"] if a == "touches" and r["body"] else (() if a == "touches" else r[a])
            if a == "touches":
                want, got = tuple(tuple(t) for t in want), tuple(tuple(t) for t in got)
            if want != got:
                bad.append("%s %r != %r" % (a, got, want))
        if r["body"]:
            for a in body:
                if getattr(o, a) != r["body"][a]:
                    bad.append("body.%s %r != %r" % (a, r["body"][a], getattr(o, a)))
        if bool(getattr(o, "recovery", False)) != bool(r["recovery"]):
            bad.append("recovery")
        if getattr(o, "needs_power", True) != r["needs_power"] or getattr(o, "med_drift", False) != r["med_drift"]:
            bad.append("needs_power / med_drift")
        if type(o).__module__ != "sentient.hollow." + r["module"]:
            bad.append("module %s" % type(o).__module__)
        if (k in D.CROWNED) != r["crowned"]:
            bad.append("crowned")
        missing = [h for h in r["hooks"] + ((r["makes"]["_how"],) if "_how" in r["makes"] else ()) if not callable(getattr(o, h, None))]
        if missing:
            bad.append("hooks %s" % missing)
        st0 = set(o.st0({"id": "t", "kind": k, "a": [0, 0, 0], "f": 0, "slots": r["slots"], "occ": [None] * r["slots"],
                         "cfg": {}}))
        if st0 != set(r["st"]):
            bad.append("st %s != st0 %s" % (sorted(r["st"]), sorted(st0)))
        check(not bad, "R-2 %s: the registered kind is its row, exactly (%s)" % (k, "; ".join(bad) or
                                                                             "label, noun, describe, slots, pose, verbs, "
                                                                             "harsh, touches, body, power, module, hooks, st"))
    for k in sorted(DECIDED_TOUCH):
        caps = DECIDED_TOUCH[k]
        for g in (1, 2):
            text = K.field(k, "describe", g).lower()
            touches = tuple(tuple(t) for t in (K.field(k, "body", g) or {}).get("touches") or ())
            bad = ["%r" % w for w in DECIDED_NEVER if w in text] + ["no %r" % w for w in DECIDED_NAMES[k] if w not in text]
            bad += ["touch %r" % (t,) for t in touches if t[1] != "pressure" or t[0] not in caps or t[2] > caps[t[0]] + 1e-9]
            if not touches:
                bad.append("no touch")
            check(not bad, "%s (gen %d): the decided describe and touches - it names %s; none of %d removed words; every "
                  "touch a pressure on %s (%s)" % (k, g, " and ".join(DECIDED_NAMES[k]), len(DECIDED_NEVER),
                                                     ", ".join("%s <= %s" % pc for pc in sorted(caps.items())),
                                                     "; ".join(bad) or "%d touches" % len(touches)))
    check(all(K.field("echo", "body", g)["posture"] == "seated" for g in (1, 2)),
          "the Echo Cistern seated in both generators (decisions.md)")
    # the modules' own numbers the rows document
    from sentient.hollow import dev_frame, dev_cocoon, dev_loom, dev_organ, dev_dynamo, dev_cradle, dev_memory, dev_echo
    S = K.SPECS
    nums = [
        ("frame: session ml", S["frame"]["session"]["cap_vol"]["ml"], dev_frame.SESSION_ML),
        ("frame: the blood-loss stop", S["frame"]["stops"][0][0][2], dev_cradle.STOP_LOSS),
        ("frame: the faint stop", S["frame"]["stops"][1][0][2], dev_frame.FAINT_C),
        ("frame: unseen restart (game hours)", S["frame"]["chores"][0]["unseen_h"] * K.GAME_HOUR, dev_frame.HALT_WAIT),
        ("frame: session deficit cap", S["frame"]["med"]["plasma"]["cap"], dev_frame.SESSION_DEF),
        ("frame: thirst a ml x 250", S["frame"]["med"]["body.thirst"]["in"], dev_frame.THIRST_ML * 250.0),
        ("cocoon: leach", -S["cocoon"]["med"]["bone"]["in"], dev_cocoon.LEACH),
        ("cocoon: bone floor", S["cocoon"]["med"]["bone"]["cap"], dev_cocoon.FLOOR),
        ("cocoon: growth hours", S["cocoon"]["session"]["cap_h"], dev_cocoon.GROW_H),
        ("cocoon: ripe", S["cocoon"]["chores"][0]["when"][0][2], dev_cocoon.FULL),
        ("loom: strain a game hour", S["loom"]["med"]["strain"]["in"], dev_loom.STRAIN_H),
        ("loom: unseen delivery", S["loom"]["chores"][0]["unseen_h"], dev_loom.DELIVER_H),
        ("loom: tray", S["loom"]["tray"]["plates"], dev_loom.TRAY_MAX),
        ("loom: v1 parts in all", sum(K.field("loom", "makes", 1).values()), sum(w for _, w in dev_loom.PARTS)),
        ("organ: hoarse a game hour", S["organ"]["med"]["hoarse"]["in"], dev_organ.HOARSE_H),
        ("dynamo: strain a game hour", S["dynamo"]["med"]["strain"]["in"], dev_dynamo.STRAIN_H),
        ("dynamo: collapse", S["dynamo"]["stops"][0][0][2], dev_dynamo.COLLAPSE),
        ("cradle: hush a game hour", S["cradle"]["med"]["hush"]["in"], dev_cradle.HUSH_UP),
        ("memory: session hours", S["memory"]["session"]["cap_h"], dev_memory.READ_H),
        ("memory: background shield", S["memory"]["mind"]["bg"]["shield"], dev_memory.BG_SHIELD),
        ("echo: session hours", S["echo"]["session"]["cap_h"], dev_echo.VOICE_H),
        ("echo: background silence", S["echo"]["mind"]["bg"]["silence"], dev_echo.BG_SILENCE),
    ]
    for f, v in dev_cradle.IN_CRADLE.items():
        nums.append(("cradle: recovery %s a game hour" % f, S["cradle"]["recovery"]["rates"][f], v / 24.0))
    for what, got, want in nums:
        check(abs(float(got) - float(want)) < 1e-4, "%s: %s (the module's %s)" % (what, got, want))
    parts = {"neural_silk": "silk", "chitin_plate": "plates", "lumen_cell": "lumen"}
    check(K.field("loom", "makes", 1) == {parts[i]: w for i, w in dev_loom.PARTS},
          "the loom's v1 makes are dev_loom.PARTS' shares (%s)" % (K.field("loom", "makes", 1),))
    from sentient.hollow import dev_frame as F
    check(F.Frame.verbs == S["frame"]["verbs"] and S["frame"]["effects"] == {"halt": "stop"} and
          S["dynamo"]["effects"] == {"jam": "jam"}, "the frame's halt stops it, the dynamo's jam jams it (3.9's keys)")
    # the minds' v1 tables
    for k in HOLDING:
        m = S[k]["mind"]
        pre = m["line_kind"] or CM.LINE_KIND.get(k, k)
        missing = [x for x in m["lines"] if pre + "." + x not in CL.LINES or pre + "." + x not in CL.THOUGHTS]
        hm = {x: CM.HM_OVER.get((k, x), CM.SPEC[x][0]) for x in CM.KIND_MODES[k]}
        hm = {x: h for x, h in hm.items() if h != x}
        check(m["branch"] == "v1" and m["modes"] == CM.KIND_MODES[k] and not missing and pre == CM.LINE_KIND.get(k, k)
              and m["pains"] in CM.PAINS and m["persona"] in CM.P_DEVICE and m["hm"] == hm,
              "%s: its MindSpec names the v1 branch - KIND_MODES, hm %s (SPEC, HM_OVER), %d line keys of '%s' in LINES "
              "and THOUGHTS (R-6), PAINS, P_DEVICE (%s)" % (k, m["hm"] or "-", len(m["lines"]), pre, missing or "all there"))
    shown = {K.SPECS[k]["mind"]["hm"].get(x, x) for k in HOLDING for x in K.SPECS[k]["mind"]["modes"]}
    check(shown <= set(K.DOC_MODES), "every hold.m a v1 kind shows is one of the 32 documented (%d)" % len(shown))
    will = {(k, fl) for k in HOLDING for fl in S[k]["mind"]["will"].values()}
    check(will == {("loom", "resist"), ("memory", "shield"), ("organ", "break"), ("echo", "silence"), ("dynamo", "resist")},
          "the will flags are captive_mind._will's five")
    for k, rd in K.WILL_READS.items():
        for fl, fn in rd.items():
            check(_reads_flag(k, fl, fn), "%s: %s reads the will flag %s (R-5: WILL_READS)" % (k, fn, fl))


# ====================================================================== R-11's tables (world-free)
def _rand_med(rng):
    if rng.random() < 0.12:                         # (near the cradle's recovered marks: every branch is reached)
        return {"plasma": rng.choice((0.05, 0.11, 0.12)), "bone": rng.choice((0.86, 0.85, 0.95)),
                "strain": rng.choice((0.1, 0.19, 0.2)), "hoarse": rng.choice((0.1, 0.29, 0.3)),
                "hush": rng.choice((0.34, 0.35, 0.6))}
    m = {}
    for f, lo, hi, marks in (("plasma", 0.0, 0.8, (0.12, 0.2, 0.25, 0.55)), ("bone", 0.6, 1.0, (0.72, 0.8, 0.85, 0)),
                             ("strain", 0.0, 1.0, (0.2, 0.3, 0.85)), ("hoarse", 0.0, 1.0, (0.3, 0.5, 0.85)),
                             ("hush", 0.0, 1.0, (0.3, 0.35))):
        if rng.random() < 0.85:
            m[f] = rng.choice(marks) if rng.random() < 0.25 else round(rng.uniform(lo, hi), 3)
    if rng.random() < 0.3:
        m["voice"] = rng.choice((True, False, None))
    return m


def _reg_stock(kind, med, fail, ease, read_idx, read_rec, doctrine, rng):
    """_stock's choice through the registry: the framework's failing first (WP-13 keeps it in cantor: recovery for a
    failing body, a better recovery kind for one in a worse), then the kind's v1 exit rules in order."""
    rec = K.recovery_for(None, 1)
    if (ease or fail) and kind not in rec:
        return rec, "failing"
    if fail:
        better = rec[:rec.index(kind)] if kind in rec else ()
        return (better, "failing") if better else (None, None)
    ctx = {"med": med, "idx": {"read": read_idx}, "taken": {"read": read_rec}, "rng": rng}
    for rule, to, why in K.exit_rules(kind, 1):
        if K.compile_rule(rule)(ctx):
            return K.resolve_to(to, doctrine, 1), why
    return None, None


@guarded
@v1_alone
def v1_tables(seed):
    fx = fixture()
    from sentient.hollow import devices as D
    rng = random.Random(seed + 11)
    doctrines = K.DOCTRINES + (None, "unknown")
    n, bad = 0, []
    for i in range(6000):
        kind = rng.choice(V1_KINDS)
        med = _rand_med(rng)
        fail, ease = rng.random() < 0.1, rng.random() < 0.08
        ri, rr = rng.choice((None, True, False)), rng.choice((None, True, False))
        doc = rng.choice(doctrines)
        s = rng.randrange(1 << 30)
        r1, r2 = random.Random(s), random.Random(s)
        a = fx.stock_choice(kind, med, fail, ease, ri, rr, doc, r1)
        b = _reg_stock(kind, med, fail, ease, ri, rr, doc, r2)
        a = (tuple(a[0]) if a[0] is not None else None, a[1])
        b = (tuple(b[0]) if b[0] is not None else None, b[1])
        n += 1
        if a != b or r1.random() != r2.random():
            bad.append((kind, med, fail, ease, ri, rr, doc, a, b))
    check(not bad, "_stock's choices: the registry's exits (+ the failing rule) give the v1 orders on %d seeded women, "
          "with the same random draws%s" % (n, (" - first: %r" % (bad[0],)) if bad else ""))
    whys = {}
    for i in range(3000):
        kind = rng.choice(V1_KINDS)
        whys.setdefault(fx.stock_choice(kind, _rand_med(rng), rng.random() < 0.1, False, rng.random() < 0.5, None,
                                        rng.choice(doctrines), random.Random(i))[1], 0)
    check({"failing", "drained", "leached", "voiceless", "spent", "rested", "read", "voice kept", "needed", None} <= set(whys),
          "the seeded women reach every branch (%s)" % ", ".join(sorted(str(w) for w in whys)))
    bad = []
    for i in range(3000):
        hive = {}
        if rng.random() < 0.8:
            hive["power"] = rng.choice((0.95, 0.94, 1.0, round(rng.uniform(0, 1), 3)))
        if rng.random() < 0.8:
            hive["lumen"] = rng.choice((7, 8, rng.randint(0, 30)))
        if rng.random() < 0.8:
            hive["doctrine"] = rng.choice(doctrines)
        s = rng.randrange(1 << 30)
        r1, r2 = random.Random(s), random.Random(s)
        if fx.staff_want(hive, r1) != K.staff_v1(hive, r2) or r1.random() != r2.random():
            bad.append(hive)
    check(not bad, "_staff's kinds: V1['staff'] gives the v1 list on 3000 seeded hives, the same random draws")
    v1c = tuple(k for k in K.CROWNED if k in V1_KINDS)      # (a v1 hive's: a factory kind has an entry gate of its own)
    bad = [m for m in (_rand_med(rng) for _ in range(4000))
           if not (fx.rested_staff(m) == K.rested(m, v1c) == K.rested(m, ("staff",)))]
    check(not bad, "cantor._rested's limits == rested(med, %s) == rested(med, ('staff',)) on 4000 women" % (v1c,))
    meds = [_rand_med(rng) for _ in range(4000)] + [dict(m, bone=b) for m in ({}, {"plasma": 0.1}, {"strain": 0.5})
                                                   for b in (0, 0.0, -0.0, None, False, "", 0.8, 0.81, 1.0)]
    bad = [m for m in meds if fx.rested_show(m) != K.rested(m, ("show",))]
    check(not bad and sum(1 for m in meds if m.get("bone") == 0 and m.get("bone") is not False) >= 9,
          "gallery._rested's limits == rested(med, ('show',)) on %d women - a bone of 0 whole, as v1's `or 1.0` (%s)"
          % (len(meds), bad[:2] or "every one"))
    bad = []
    for i in range(3000):
        m, doc, fail = _rand_med(rng), rng.choice(doctrines), rng.random() < 0.2
        if tuple(fx.first_order(m, doc, fail)) != K.first_order_v1(m, doc, fail):
            bad.append((m, doc, fail))
    check(not bad, "first_station's order == first_order_v1 on 3000 women")
    bad = []
    for i in range(2000):
        m, doc, fail = _rand_med(rng), rng.choice(doctrines), rng.random() < 0.2
        order = rng.choice((None, {}, {"fb": ["cradle", "berth"]}, {"fb": ["orchard"]}, {"id": "n1", "to": "d1"}))
        if K.fallback_for(m, order, doc, gen=1, failing=fail) != tuple(fx.first_order(m, doc, fail)):
            bad.append((m, order, doc, fail))
    check(not bad, "fallback_for(gen 1) == first_station's order on 2000 women and orders (HollowLead, _bg_orders: "
          "the v1 fallback, whatever the order carries)%s" % ((" - first: %r" % (bad[0],)) if bad else ""))
    reach = {"cradle"} | {k for d in doctrines for k in K.first_station_v1(d)} | set(K.recovery_for(None, 1))
    check(all(K.entry_rule(k, 1) is None for k in reach),
          "first_station's kinds have no entry gate in a v1 hive: ECONOMY 4.5's gate filter changes no v1 choice (%s)"
          % ", ".join(sorted(reach)))
    check(all(K.first_station_v1(d) == tuple(fx.first_order({"hush": 1.0}, d, False)) for d in doctrines),
          "first_station_v1(doctrine) is the doctrine's list")
    check(all(K.prefill_fav(d, 1) == fx.prefill_fav(d) for d in doctrines), "_prefill's favourites == prefill_fav(d, 1)")
    check(all(K.doctrine_wants(d, 1) == fx.DOCTRINE_WANTS.get(d) for d in doctrines),
          "DOCTRINE_WANTS == doctrine_wants(d, 1), duplicates kept (None for an unknown doctrine)")
    pw = [0, 0.0, -0.0, None, False, True, "", "0.3", "0.9", 0.59, 0.6, 0.61, 1.0, float("inf"), float("nan")] + \
        [rng.uniform(0, 1) for _ in range(200)]
    bad = [p for p in pw if K.crown_order(p) != fx.work_order(p)]
    check(not bad and K.crown_order({}.get("power", 1.0)) == fx.work_order({}.get("power", 1.0)) == ("loom", "dynamo"),
          "holds._work_devs' order == crown_order(power) on %d powers - the wheel first under 0.6, a falsy power (None, "
          "0, '') as low as v1's `or 0.0`, a hive without one not low (%s)" % (len(pw), bad or "every one"))
    check(K.CROWNED == D.CROWNED and v1c == fx.CROWNED and v1c + K.kinds_with_hook("serve") == fx.CROWN_WALKS,
          "CROWNED == devices.CROWNED; in a v1 hive the crown walks her to %s + the feeders (cantor._order)" % (v1c,))
    # (devices.RECOVERY is made once, as devices loads, with the care kinds live by then: a v1 hive has the first two)
    check(all(K.recovery_for(v, 1) == fx.RECOVERY for v in K.VITALS + (None,)) and
          tuple(k for k in D.RECOVERY if k in V1_KINDS) == fx.RECOVERY,
          "recovery_for(vital) == devices.RECOVERY, of v1's kinds, for every vital (the cradle, then the berth)")
    def sw(f):
        return {"sitting": f["sitting"], "working": f["working"]}
    bad = [k for k in HOLDING if sw(K.flags(k)) != fx.held_flags(K.SPECS[k]["pose"]) and k != "echo"]
    check(not bad, "update_held's flags from the posture == v1's from the pose (%s)" % (bad or "every kind"))
    check(sw(K.flags("echo")) == {"sitting": True, "working": False} and fx.held_flags("echo")["sitting"] is False,
          "the Echo Cistern seated (decisions.md) sits - the one flag that changes, with WP-08's seat")
    m = {"plasma": 0.0, "bone": 1.0, "strain": 0.0, "hoarse": 0.0, "hush": 0.2}
    check(not K.rested(m, ("recovered",)) and K.rested(m, ("recovered",), purged=True),
          "F-11: a purged cradle waives the hush mark - and nothing else")
    check(not K.rested(dict(m, plasma=0.2), ("recovered",), purged=True), "F-11: a drained woman stays, purged or not")


# ====================================================================== the other sites (world-free)
def _walkers(occ, st):
    """The dynamo's walkers on their feet, as its st says (st.spin: dev_dynamo.SPIN_PER a walker)."""
    from sentient.hollow import dev_dynamo
    n = sum(1 for o in occ if o)
    return max(0, min(n, int(round(float(st.get("spin", dev_dynamo.SPIN_PER * n)) / dev_dynamo.SPIN_PER))))


@guarded
@v1_alone
def other_sites(seed):
    """The rest of economy_minds.md 4.5's sites (and the few it does not list) against their frozen v1 forms."""
    fx = fixture()
    S = K.SPECS
    rng = random.Random(seed + 23)
    # manager._hive_beat: who makes power and reach, and how much a walker or a voice
    check(K.kinds_making("power", 1) == fx.POWER_KINDS and K.kinds_making("reach", 1) == fx.REACH_KINDS,
          "_hive_beat's makers: kinds_making('power', 1) %s, kinds_making('reach', 1) %s"
          % (K.kinds_making("power", 1), K.kinds_making("reach", 1)))
    bad = []
    for i in range(2000):
        occ = [rng.choice(("n1", None)) for _ in range(3)]
        st = {}
        if rng.random() < 0.85:
            st["spin"] = rng.choice((0.0, 0.25, 0.5, 0.75, 0.6, 0.12, rng.uniform(0, 1)))
        if rng.random() < 0.3:
            st["jam"] = rng.random() < 0.5
        broken = rng.random() < 0.1
        for kind in ("dynamo", rng.choice(V1_KINDS)):
            want = fx.beat_power(kind, occ, st, broken)
            got = 0.0
            if kind in K.kinds_making("power", 1) and not st.get("jam") and not broken:
                got = S[kind]["makes"]["power"] * _walkers(occ, st)
            if abs(want - got) > 1e-9:
                bad.append((kind, occ, st, broken, want, got))
    check(not bad, "_hive_beat's power: makes.power x the walkers on their feet == v1's on 4000 devices%s"
          % ((" - first: %r" % (bad[0],)) if bad else ""))
    per = K.field(K.kinds_making("reach", 1)[0], "makes", 1)["reach"]
    check(all(abs(fx.beat_reach(v, c) - (K.clamp(0.25 + per * v) if c else 0.1)) < 1e-12 for v in range(13)
              for c in (True, False)), "_hive_beat's reach: 0.25 + makes.reach (%s) a voice, the Cantor alive" % per)
    # cantor._stock's pens, cantor._rested's sources, the gallery's stock, the Keeper's store line
    doctrines = K.DOCTRINES + (None, "unknown")
    check(all(tuple(fx.pen_choice(f, d)) == (K.mend_kinds(1) if f else K.resolve_to(("@wants", "berth"), d, 1))
              for f in (True, False) for d in doctrines),
          "_stock's pens: a failing woman to the menders %s, the rest where the doctrine wants" % (K.mend_kinds(1),))
    src = K.staff_sources(1)
    check(src == tuple(sorted(fx.RESTED_FROM, key=fx.RESTED_FROM.get)) and
          all(src.index(k) == fx.RESTED_FROM[k] for k in src),
          "_rested's sources: staff_sources(1) %s - the stores, then the menders (the score its index)" % (src,))
    check(K.store_kinds(1) == fx.SHOW_FROM == fx.STORE_LINE,
          "the stores %s: the gallery's specimens, the Keeper's 'choir_store'" % (K.store_kinds(1),))
    check(K.machines(1) == tuple(k for k in V1_KINDS if k not in fx.NOT_MACHINES),
          "the Wright's 'a machine looked over': machines(1), every kind but %s" % (K.V1["not_machines"],))
    check(K.kinds_with_hook("serve") == fx.FEEDERS and K.kinds_with_hook("bowl") == fx.FEEDERS,
          "the feeders: kinds_with_hook('serve') == kinds_with_hook('bowl') == %s" % (fx.FEEDERS,))
    bad = [k for k in V1_KINDS if K.flags(k)["lies"] != fx.held_idle(S[k]["pose"]) and S[k]["holds"]]
    check(not bad, "update_held's faint anim: flags()['lies'] (lying, curled) == v1's idle poses (%s)"
          % (bad or ", ".join(k for k in V1_KINDS if K.flags(k)["lies"])))
    # alien_mind._wright and _drone: the machine jobs, as the chores give them (when, score)
    bad, n_jobs = [], 0
    for i in range(6000):
        kind = rng.choice(V1_KINDS)
        st = {}
        if rng.random() < 0.8:
            st["on"] = rng.choice((True, False, None, 0))
        if rng.random() < 0.7:
            st["grow"] = rng.choice((0.0, 0.5, 0.94, 0.95, 0.96, 1.0, 1.3, rng.uniform(0, 1)))
        if rng.random() < 0.7:
            st["tray"] = rng.choice((0, 1, 2, 4))
        if rng.random() < 0.5:
            st["jam"] = rng.choice((True, False, None))
        occ = [rng.choice(("n1", None))]
        power = rng.choice((0.1, 0.15, 0.16, 0.5, 1.0, rng.uniform(0, 1)))
        plasma = rng.choice((0.0, 0.3, 0.49, 0.5, 0.6))
        tend = rng.uniform(0, 1)
        ctx = K.context(med={"plasma": plasma}, dev={"st": st, "occ": occ, "slots": 1}, hive={"power": power})
        for caste, want in (("wright", fx.wright_jobs(kind, st, any(occ), power, plasma, tend)),
                            ("drone", fx.drone_jobs(kind, st, tend))):
            got = [(K.chore_score(c, caste, tend), c["job"]) for c in K.chores_for(kind, 1)
                   if caste in c["caste"] and c["job"] != "skin" and K.compile_rule(c["when"])(ctx)]
            n_jobs += len(want)
            if sorted(j for _, j in got) != sorted(j for _, j in want) or \
                    any(abs(a - b) > 1e-9 for (a, _), (b, _) in zip(sorted(got, key=lambda x: x[1]),
                                                                    sorted(want, key=lambda x: x[1]))):
                bad.append((kind, caste, st, occ, power, plasma, want, got))
    check(not bad and n_jobs > 500, "_wright's and _drone's machine jobs == the chores' when and score on 6000 devices "
          "(%d jobs)%s" % (n_jobs, (" - first: %r" % (bad[0],)) if bad else ""))
    skin = [c for c in K.chores_for("skinvat", 1) if c["job"] == "skin"]
    check(len(skin) == 1 and skin[0]["w"] == fx.SKIN_W and skin[0]["caste"] == ("wright",) and not skin[0]["score"],
          "_skin_jobs: the skin vat's skin chore, w %s for a Wright" % fx.SKIN_W)
    # alien_actions.HollowTend: each v1 job's seconds and its anim
    jobs = [(k, c) for k in V1_KINDS for c in K.chores_for(k, 1)]
    bad = [(k, c["job"]) for k, c in jobs if c["job"] not in fx.TEND_DUR or c["dur"] != fx.TEND_DUR[c["job"]]
           or (c["anim"] == "work") != (c["job"] in fx.TEND_WORK)]
    check(not bad and {c["job"] for _, c in jobs} == set(fx.TEND_DUR),
          "HollowTend: every v1 chore's dur and anim are its job's (%s)" % (bad or ", ".join(sorted({c["job"] for _, c in jobs}))))
    # every extension a site calls by name is a hook its kind's row declares
    pairs = set()
    for mod in ("alien_actions", "alien_mind", "holds", "devices", "cantor", "manager", "gallery", "captive_mind"):
        text = open(os.path.join(ROOT, "sentient", "hollow", mod + ".py"), encoding="utf-8").read()
        pairs |= {("kind", a, b) for a, b in re.findall(r'kind_ext\("([a-z_]+)", "([a-z_]+)"\)', text)}
        pairs |= {("module", a, b) for a, b in re.findall(r'(?<![a-z_])ext\("(dev_[a-z_]+)", "([a-z_]+)"\)', text)}
    bad = []
    for how, a, hook in sorted(pairs):
        kinds = [a] if how == "kind" else [k for k in V1_KINDS if S[k]["module"] == a]
        if not any(k in S and hook in S[k]["hooks"] for k in kinds):
            bad.append("%s.%s" % (a, hook))
    check(len(pairs) >= 12 and not bad, "every kind_ext / ext a site calls names a hook of its kind's row (%d calls%s)"
          % (len(pairs), "; missing: %s" % bad if bad else ""))


# ====================================================================== R-1, R-2, R-10: the registered kinds are the rows'
@guarded
def gallery_rested():
    """gallery._rested itself (the gallery's call of the registry's "show" mark, not only the accessor) against its v1
    form at 76526d4, on a woman with a healthy, awake body: a grid just short of, at and past each show mark (plasma 0.2,
    strain 0.3, hoarse 0.5, bone 0.8; a field missing, None or False read as v1 read it; a bone of 0 read whole); failing
    or fainted: never shown."""
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    import hollowstand as HS
    from sentient.hollow import gallery as GL
    fx = fixture()

    def v1(med):                                    # (76526d4's gallery._rested on her med)
        return fx.rested_show(med)
    H = HS.stand_h()
    n = HS.woman(H, "gr1", seed=7)
    bad, fit, cases = [], 0, 0
    for p in (0.0, 0.19, 0.2, 0.21, 0.25, None, False):
        for s in (0.0, 0.29, 0.3, 0.31):
            for h in (0.0, 0.49, 0.5, 0.51):
                for b in (1.0, 0.81, 0.8, 0.79, 0, None):
                    med = {k: v for k, v in (("plasma", p), ("strain", s), ("hoarse", h), ("bone", b)) if v is not None}
                    n.d["med"] = med
                    got, want = GL._rested(n), v1(med)
                    cases += 1
                    fit += int(want)
                    if got != want:
                        bad.append((med, got, want))
    check(not bad and 0 < fit < cases, "gallery._rested at the show marks == its v1 form on %d women (%d fit): %s"
          % (cases, fit, bad[:2] or "every one"))
    n.d["med"] = {}
    ok_body = GL._rested(n)
    n.d["failing"] = True
    failing = GL._rested(n)
    n.d.pop("failing")
    n.body.consciousness, n.body.unconscious = 0.1, True
    fainted = GL._rested(n)
    check(ok_body and not failing and not fainted, "gallery._rested: a rested woman is shown; failing or fainted, never")


@guarded
def r1_r2_r10():
    from sentient.world import blocks as B
    from sentient.hollow import alloc as A, devices as D
    from sentient.hollow import dev_basic as DB
    from sentient.hollow import hive_gen as HG
    from sentient.hollow.hive2 import table as T
    S = K.SPECS
    # R-1: the anchor blocks
    check(set(B.HOLLOW_DEVICE) == set(S), "R-1: blocks.HOLLOW_DEVICE names exactly the rows (%d)" % len(S))
    bad = [k for k in S if B.BLOCKS[B.HOLLOW_DEVICE[k]]["label"] != S[k]["block"]["label"]
           or B.BLOCKS[B.HOLLOW_DEVICE[k]]["shape"] != S[k]["block"]["shape"]
           or tuple(B.BLOCKS[B.HOLLOW_DEVICE[k]]["color"]) != tuple(S[k]["block"]["rgb"])
           or B.BLOCKS[B.HOLLOW_DEVICE[k]]["light"] != S[k]["block"]["light"]
           or B.HOLLOW_DEVICE[k] != S[k]["block"]["id"]]
    check(not bad, "R-1: each anchor block's id, label, shape, colour and light are its row's (%s)" % (bad or "all"))
    # R-2: the registered kinds
    check(set(D.KINDS) == set(S), "R-2: devices.KINDS names exactly the rows (%s)"
          % (sorted(set(D.KINDS) ^ set(S)) or "the %d" % len(S)))
    # the bones are a cache of the rows: no literal left in dev_basic's classes, and from_spec follows a row
    tree = ast.parse(open(os.path.join(ROOT, "sentient", "hollow", "dev_basic.py"), encoding="utf-8").read())
    lit = []
    for node in tree.body:
        if isinstance(node, ast.ClassDef) and node.name != "_Fixture":
            for st in node.body:
                if isinstance(st, ast.Assign):
                    for t in st.targets:
                        if isinstance(t, ast.Name) and t.id in DB.ROW_ATTRS + DB.BODY_ATTRS:
                            lit.append("%s.%s" % (node.name, t.id))
            decos = [d.id for d in node.decorator_list if isinstance(d, ast.Name)]
            if decos != ["register", "from_spec"]:
                lit.append("%s decorators %s" % (node.name, decos))
    check(not lit, "R-2: dev_basic's bones repeat no row value - every one @register @from_spec, no class literal of "
          "%d row attributes (%s)" % (len(DB.ROW_ATTRS + DB.BODY_ATTRS), lit or "none"))
    row = copy.deepcopy(S["frame"])
    row["describe"], row["free_s"], row["body"]["touches"] = "A test describe.", 9.5, (("back", "pressure", 0.05),)
    saved = S["frame"]
    try:
        S["frame"] = row
        cls = DB.from_spec(type("ProbeFrame", (D.Kind,), {"kind": "frame"}))
        ok = cls.describe == "A test describe." and cls.free_s == 9.5 and cls.touches == (("back", "pressure", 0.05),)
        cls.verbs["probe"] = "info"
        ok = ok and "probe" not in row["verbs"]
    finally:
        S["frame"] = saved
    check(ok, "R-2: from_spec copies the row onto the class (a changed row changes the class; a changed class attribute "
          "never moves the row)")
    try:
        DB.from_spec(type("ProbeNone", (D.Kind,), {"kind": "no_such_kind"}))
        check(False, "R-2: from_spec of a kind without a row raises (never silently the defaults)")
    except KeyError:
        check(True, "R-2: from_spec of a kind without a row raises KeyError (never silently the defaults)")
    sp = [k for k in S if D.KINDS[k].sp is not S[k]]
    check(not sp and D.Kind().sp is None, "R-2: Kind.sp is the kind's row (None for the base) (%s)" % (sp or "all %d" % len(S)))
    # R-10: the crowned kinds, the stock kinds
    check(D.CROWNED == K.CROWNED == CROWN, "R-10: devices.CROWNED == kindspec.CROWNED %s" % (K.CROWNED,))
    keep = {k for k in S if S[k]["holds"] and S[k]["capacity"]}
    check(keep & set(V1_KINDS) == set(HG.CAPTIVE_KINDS) & set(S), "R-10: v1 hive_gen.CAPTIVE_KINDS (the stock) are the v1 rows "
          "that hold and count %s" % sorted(keep & set(V1_KINDS)))
    # the kinds a woman only passes through, and the care kinds she comes back from, hold her and are not stock (integration 2.1)
    through = {"maw", "throatway", "carousel", "lavage", "drover", "consoler", "orchard", "somnarium", "arbour", "litter"}
    check({k for k in S if S[k]["holds"] and not S[k]["capacity"]} == through,
          "integration 2.1: the kinds that hold and do not count are the passing and the care kinds %s" % sorted(through))
    placed = {k for k in S if k in T.KIND_SHAPE}              # (all of v1's and the factory's; the Works' once the layout has them)
    check(set(V1_KINDS + FACTORY) <= placed, "the factory layout knows v1's 14 kinds and the factory's 33 (%s)"
          % (sorted(set(V1_KINDS + FACTORY) - placed) or "all, and %d of the Works' nine" % len(placed & set(WORKS))))
    want = {k for k in placed if S[k]["holds"]} - {"maw"} | {"stand", "pen"}
    check(set(T.KEEPING) == want and len(T.KEEPING) == len(want), "the factory layout's places (hive2/table.KEEPING, a plan's "
          "`capacity`) are every kind that holds but the Maw, with the stands and the pens (%s)" % (sorted(set(T.KEEPING) ^ want) or "agrees"))
    hive = {"devices": {}}
    for i, k in enumerate(S):
        hive["devices"]["d%d" % i] = {"kind": k, "slots": max(1, S[k]["slots"])}
    want = sum(max(1, S[k]["slots"]) for k in keep)
    got = D.Devices.capacity(None, hive)
    check(got == want, "R-10: Devices.capacity counts the places of the rows that hold and count (%d)" % got)
    # the sites read the registry: no kind named by a string literal in the Cantor's or the gallery's code (but the
    # crown's task word "vine" - holds' vocabulary - the Cantor's order token "maw": the intake, not a device - and "press",
    # the dose a fever needs: a role of alloc.ROLES, the dose's own field and the order's reason, never the Husk Press)
    import tokenize
    check(A.ROLES["press"] == ("thorn",) and "press" not in [k for ks in A.ROLES.values() for k in ks],
          "the role `press` is the Thorn's, and no role names the Husk Press (%s)" % (A.ROLES["press"],))
    for mod, allowed in (("cantor", {("vine", '"k": "vine"'), ("maw", 'to == "maw"'), ("press", 'dose.get("press")'),
                                     ("press", 'A.role(D.plan, "press")'), ("press", '"why": "press"')}), ("gallery", set())):
        hits = []
        with open(os.path.join(ROOT, "sentient", "hollow", mod + ".py"), encoding="utf-8") as f:
            lines = f.read().splitlines()
        with open(os.path.join(ROOT, "sentient", "hollow", mod + ".py"), "rb") as f:
            for tok in tokenize.tokenize(f.readline):
                if tok.type != tokenize.STRING:
                    continue
                try:
                    val = ast.literal_eval(tok.string)
                except Exception:
                    continue
                if val in S:
                    line = lines[tok.start[0] - 1]
                    if not any(val == k and frag in line for k, frag in allowed):
                        hits.append((val, line.strip()[:60]))
        check(not hits, "economy_minds.md 4.5: %s.py names no kind in its code - the registry does (%s)"
              % (mod, hits or "none"))


# ====================================================================== R-11: the v1 decisions on recorded fixture hives
R11_KINDS = (("berth", (4, 6)), ("frame", (2, 3)), ("cocoon", (1, 2)), ("loom", (1, 2)), ("memory", (1, 2)),
             ("cradle", (2, 3)), ("organ", (1, 2)), ("dynamo", (1, 1)), ("echo", (1, 1)), ("maw", (0, 1)),
             ("vine", (1, 1)))
# a woman's state and where she is put (her kind first, else anywhere free): each exit just past its v1 mark, and just
# short of it (the marks the registry must reproduce exactly)
R11_PROFILES = (
    ("drained", ("frame",), {"plasma": (0.55, 0.7)}), ("near_drained", ("frame",), {"plasma": (0.5, 0.549)}),
    ("leached", ("cocoon",), {"bone": (0.62, 0.72)}), ("near_leached", ("cocoon",), {"bone": (0.721, 0.76)}),
    ("voiceless", ("organ",), {"hoarse": (0.85, 0.95)}), ("near_voiceless", ("organ",), {"hoarse": (0.8, 0.849)}),
    ("spent", ("loom", "dynamo"), {"strain": (0.85, 0.95)}), ("near_spent", ("loom", "dynamo"), {"strain": (0.8, 0.849)}),
    ("rested", ("cradle", "berth"), {"plasma": (0.0, 0.11), "bone": (0.86, 1.0), "strain": (0.0, 0.19),
                                     "hoarse": (0.0, 0.29), "hush": (0.35, 0.8)}),
    ("worn", ("cradle", "berth"), {"plasma": (0.2, 0.3), "bone": (0.78, 0.82), "strain": (0.25, 0.35), "hush": (0.2, 0.4)}),
    # fit to work but not yet rested by the cradle's mark (she stays there through _stock): _rested's racks-then-cradles
    ("recovering", ("cradle",), {"plasma": (0.12, 0.25), "bone": (0.85, 1.0), "strain": (0.0, 0.3), "hush": (0.0, 0.34)}),
    ("stored", ("berth",), {"plasma": (0.0, 0.25), "bone": (0.8, 1.0), "strain": (0.0, 0.3)}),
    ("read", ("memory",), {}), ("voiced", ("echo",), {"voice": True}), ("any", (), {}))


def _r11_world(seed, n_hives=12):
    """The recorded fixture hives: 12 v1 hives on one stand-in H (tests/hollowstand.py), seeded - every v1 holding kind
    (with places to spare), devices broken, off and jammed, women in every state (each exit just past its mark and just
    short of it, rested and worn stock in the racks and the cradles, read, voiced, failing out of the world, eased in the
    world, in the pens), orders stale, standing, to a pen, to the Maw and to a stand."""
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    import hollowstand as HS
    H = HS.stand_h()
    rng = random.Random(seed)
    now = H.now()
    doctrines = K.DOCTRINES + (None, "unknown")
    hives = []
    for h in range(n_hives):
        hid = "r%d" % h
        hive = HS.v1_hive(H, hid=hid, doctrine=doctrines[h % len(doctrines)], at=(h * 400, 60, 0),
                          power=rng.choice((1.0, 0.94, 0.95, 0.5)), lumen=rng.choice((3, 7, 8, 20)))
        i = 0
        for kind, (lo, hi) in R11_KINDS:
            for _ in range(rng.randint(lo, hi)):
                i += 1
                dev = HS.device(H, hive, kind, i=h * 100 + i, a=[h * 400 + 3 * i, 46, 3 * (i % 5)])
                r = rng.random()
                if r < 0.05:
                    dev["broken"] = True
                elif r < 0.08:
                    dev["on"] = False
                elif r < 0.12 and kind == "dynamo":
                    dev["st"]["jam"] = True
        for p in range(rng.randint(1, 2)):
            hive["pens"].append({"id": "%s:pen%d" % (hid, p), "cells": [[h * 400 + 2 * p + c, 46, 40] for c in range(3)],
                                 "occ": []})
        H.devices.index_hive(hive)
        free = [(d, s) for d in sorted(hive["devices"].values(), key=lambda d: d["id"])
                if K.SPECS[d["kind"]]["holds"] for s in range(int(d["slots"]))]
        rng.shuffle(free)
        women = []
        for w in range(rng.randint(11, 16)):
            nid = "%s_w%d" % (hid, w)
            name, kinds, marks = R11_PROFILES[rng.randrange(len(R11_PROFILES))]
            med = {"plasma": round(rng.uniform(0.0, 0.4), 3), "bone": round(rng.uniform(0.8, 1.0), 3),
                   "strain": round(rng.uniform(0.0, 0.5), 3), "hoarse": round(rng.uniform(0.0, 0.5), 3),
                   "hush": round(rng.uniform(0.0, 0.6), 3)}
            for f, v in marks.items():
                med[f] = v if not isinstance(v, tuple) else round(rng.uniform(*v), 3)
            n = HS.woman(H, nid, seed=rng.randrange(1 << 30), med=med)
            women.append(n)
            spot = next((x for x in free if x[0]["kind"] in kinds), None) or (free[0] if free and not kinds else None)
            if spot is not None and rng.random() < 0.85:
                free.remove(spot)
                dev, slot = spot
                if rng.random() < 0.25 and not dev.get("broken"):
                    ah = HS.hold_in(H, hive, dev, n, slot)          # (in the world: her record is the truth)
                    if rng.random() < 0.2:
                        ah["ease"] = "blood"
                    if name == "read" or rng.random() < 0.1:
                        n.d["taken"]["read"] = True
                elif HS.hold_out(H, hive, dev, n, slot) is None:
                    sm = H.s.npcs.index[n.id]
                    if name == "read" or rng.random() < 0.2:
                        sm["taken"]["read"] = True
                    if rng.random() < 0.1:
                        sm["failing"] = {"v": rng.choice(("blood", "water", "cold")), "t": round(now - 50.0, 1)}
            else:
                pen = H.pen_for(hive)
                H.mark_taken(H.s.npcs.records[n.id], hive, "a1", how="raid", stage="pen")
                H.s.npcs.index[n.id]["taken"] = {"hive": hid, "stage": "pen"}
                H.pen_put_record(hive, pen, n.id)
                if rng.random() < 0.2:
                    H.s.npcs.index[n.id]["failing"] = {"v": "blood", "t": round(now - 50.0, 1)}
            hive["captives"].append(n.id)
        devs = sorted(hive["devices"].values(), key=lambda d: d["id"])
        for n in rng.sample(women, min(4, len(women))):
            to = rng.choice([d["id"] for d in devs] + ["pen", "maw", "stand:1,2,3"])
            hive["orders"].append({"id": n.id, "to": to, "why": "test",
                                   "t": round(now - rng.choice((10.0, 600.0, 1300.0)), 1)})
        hives.append(hive)
    return H, hives


def _r11_state(H, hives):
    """Everything the decisions may change: the hives' orders, places, pens and stats; the index; the records; the log."""
    mgr = H.s.npcs
    out = {"hives": [{k: hv.get(k) for k in ("orders", "pens", "captives", "stats")} for hv in hives],
           "occ": {d["id"]: list(d["occ"]) for hv in hives for d in hv["devices"].values()},
           "index": {nid: {k: sm.get(k) for k in ("taken", "pos", "pinned", "med", "failing", "ax")}
                     for nid, sm in mgr.index.items()},
           "records": mgr.records, "active": {nid: n.d for nid, n in mgr.active.items()},
           "log": [e["text"] for e in H.events]}
    return json.loads(json.dumps(out, sort_keys=True, default=str))


def _r11_unmark(state):
    """A _r11_state without the captives' identification fields - med.band/mark and taken.band/mark in the index and the
    records - which WP-14 changed on purpose (a pre-filled captive is banded, as the Maw bands, never marked)."""
    out = json.loads(json.dumps(state))
    for part in ("index", "records"):
        for rec in (out.get(part) or {}).values():
            if not isinstance(rec, dict):
                continue
            for key in ("med", "taken"):
                d = rec.get(key)
                if isinstance(d, dict):
                    d.pop("band", None)
                    d.pop("mark", None)
    return out


@guarded
def r11_world(seed):
    """R-11 (economy_minds.md 4.6): the registry-driven sites against the frozen v1 code on 12 recorded fixture hives."""
    import hollowstand as HS                        # (on sys.path from _r11_world)
    from sentient.hollow import cantor as C
    from sentient.hollow.manager import HollowManager as HM
    fx = fixture()
    H, hives = _r11_world(seed)
    Hb = HS.clone(H)
    hives_b = [Hb.hives[hv["id"]] for hv in hives]
    now = H.now()
    draws_a, draws_b, orders = [], [], 0
    for i, (ha, hb) in enumerate(zip(hives, hives_b)):
        s = seed * 7919 + i
        random.seed(s)
        r = random.Random(s + 1)
        C._stock(H, ha, now, r)
        C._staff(H, ha, now, r)
        draws_a.append((r.random(), random.random()))
        random.seed(s)
        r = random.Random(s + 1)
        fx._stock(Hb, hb, now, r)
        fx._staff(Hb, hb, now, r)
        draws_b.append((r.random(), random.random()))
        orders += len(ha.get("orders") or ())
    sa, sb = _r11_state(H, hives), _r11_state(Hb, hives_b)
    diff = [k for k in sa if sa[k] != sb[k]]
    moved = sum(1 for e in sa["log"] if " was moved to " in e)
    check(not diff and draws_a == draws_b and moved >= 12 and orders >= 6,
          "R-11: cantor._stock and _staff (the registry's exits, recovery kinds, wants, stores, staffing) == the frozen "
          "v1 code on %d recorded fixture hives - the same orders (%d standing), puts (%d moved), pens, records, logs and "
          "random draws (%s)" % (len(hives), orders, moved, diff or "identical"))
    # manager.first_station (WP-30 moves it to the registry; v1 decides as before)
    bad, n_fs = [], 0
    for ha, hb in zip(hives, hives_b):
        for nid in sorted(ha["captives"]):
            if nid in H.s.npcs.active:
                continue
            for hush in (None, 0.1, 0.5):
                rec = json.loads(json.dumps(H.s.npcs.records[nid]))
                if hush is not None:
                    rec.setdefault("med", {})["hush"] = hush
                a = HM.first_station(H, ha, rec)
                b = fx.first_station(H, ha, rec)
                n_fs += 1
                if (a or {}).get("id") != (b or {}).get("id"):
                    bad.append((nid, hush, (a or {}).get("id"), (b or {}).get("id")))
    check(not bad and n_fs > 100, "R-11: manager.first_station == the frozen v1 first_station for %d records (%s)"
          % (n_fs, bad[:2] or "every one"))
    # manager._prefill (WP-30 moves its favourites to kindspec.prefill_fav)
    bad, unbanded = [], []
    for j in range(2):
        Hp = HS.stand_h()
        Hp.s.towns = [{"id": "t%d" % k, "name": "Town %d" % k, "culture": "hearth", "x": 300.0 * (k + 1), "z": 40.0 * k,
                       "wealth": 0.4, "civ": None} for k in range(4)]
        Hp.s.hist = None
        nxt = [0]

        def new_id(nxt=nxt):
            nxt[0] += 1
            return "p%d" % nxt[0]

        def register(d, mgr=Hp.s.npcs):
            mgr.index[d["id"]] = {"id": d["id"], "name": d.get("name"), "first": d.get("first"), "sex": d.get("sex"),
                                  "age": d.get("age"), "alive": True, "town": d.get("town")}
        Hp.s.npcs.new_id = new_id
        Hp.s.npcs._register = register
        Hp._stow = lambda hive, items, money: None
        hive = HS.v1_hive(Hp, hid="pf%d" % j, doctrine=K.DOCTRINES[j * 2])
        for i, (kind, (lo, hi)) in enumerate(R11_KINDS):
            for k in range(hi):
                HS.device(Hp, hive, kind, i=i * 10 + k, a=[3 * (i * 10 + k), 46, 0])
        hive["pens"].append({"id": "pf%d:pen" % j, "cells": [[c, 46, 30] for c in range(3)], "occ": []})
        Hq = HS.clone(Hp)
        Hq.s.npcs.new_id, Hq.s.npcs._register, Hq._stow = new_id, register, Hp._stow
        nxt0 = nxt[0]
        HM._prefill(Hp, Hp.hives[hive["id"]], random.Random(seed + j), None)
        nxt[0] = nxt0
        rq = Hq.s.npcs

        def register_q(d, mgr=rq):
            mgr.index[d["id"]] = {"id": d["id"], "name": d.get("name"), "first": d.get("first"), "sex": d.get("sex"),
                                  "age": d.get("age"), "alive": True, "town": d.get("town")}
        Hq.s.npcs._register = register_q
        fx._prefill(Hq, Hq.hives[hive["id"]], random.Random(seed + j), None)
        a, b = _r11_state(Hp, [Hp.hives[hive["id"]]]), _r11_state(Hq, [Hq.hives[hive["id"]]])
        # WP-14 bands a pre-filled captive (dev_maw.band_record: med.band and taken.band, the Maw's band - WP-08's residue,
        # 'never a glyph') where v1 set med.mark/taken.mark: the decisions R-11 freezes - who, where, which place - are
        # compared without those identification fields, and every pre-filled captive is checked to wear her band
        for nid, sm in a["index"].items():
            if (sm.get("taken") or {}).get("hive") == hive["id"]:
                med = sm.get("med") or {}
                if not med.get("band") or med.get("mark"):
                    unbanded.append((hive["id"], nid, med.get("band"), med.get("mark")))
        a, b = _r11_unmark(a), _r11_unmark(b)
        held = sum(1 for d in Hp.hives[hive["id"]]["devices"].values() for o in d["occ"] if o)
        if a != b or held < 3:
            bad.append((hive["id"], held, [k for k in a if a[k] != b[k]]))
    check(not bad, "R-11: manager._prefill == the frozen v1 _prefill on 2 seeded hives - the same women in the same places "
          "(%s)" % (bad or "identical"))
    check(not unbanded, "R-11: every pre-filled captive wears the Maw's band (med.band), never v1's mark (%s)"
          % (unbanded[:3] or "all banded"))


# ====================================================================== the accessors
@guarded
@v1_alone
def accessors():
    try:
        K.spec("pen")
        check(False, "spec() of an unknown kind raises KeyError")
    except KeyError:
        check(True, "spec() of an unknown kind raises KeyError (never silently empty)")
    check(K.live("frame") and not K.live("pen") and not K.live("orrery"), "live(): a kind's flag (a stub's False); anything "
          "else False")
    check(K.live_kinds() == V1_KINDS, "live_kinds(): the 14")
    check(K.exit_rules("frame", 1)[0][1] == ("cradle", "berth") and K.exit_rules("frame", 2)[0][1] == ("orchard", "cradle", "berth"),
          "exit_rules: the frame's drained exit, to the Orchard first in a v2 hive")
    check(K.entry_rule("frame", 1) is None and K.entry_rule("frame", 2) == [["med.plasma", "<", 0.12], ["med.hb", "<", 0.15]],
          "entry_rule: no gate on the v1 frame, ECONOMY R3's in a v2 hive")
    check(K.session_of("loom", 1) == {"kind": "session"} and K.session_of("loom", 2) == {"kind": "shift"},
          "session_of: the loom's v1 session, a shift in a v2 hive")
    check(K.field("loom", "makes", 1) == {"plates": 0.35, "silk": 0.45, "lumen": 0.2} and
          K.field("loom", "makes", 2) == {"plates": 0.5, "silk": 0.3, "lumen": 0.2} and
          K.field("frame", "exit", 2) != K.field("frame", "exit", 1) and K.field("frame", "exit", 1) == K.SPECS["frame"]["exit"],
          "field(): a gen-2 hive reads a kind's v2 override (the loom's part split, the frame's exits), a gen-1 hive the row")
    check(K.field("maw", "describe", 2) == K.field("maw", "describe", 1) and "band" in K.field("maw", "describe", 1)
          and "describe" not in K.SPECS["maw"]["v2"],
          "field(): the Maw bands her in both generators (decisions.md: the v1 Maw's removable band) - no v2 override")
    try:
        K.field("loom", "makes")
        check(False, "field() needs the hive's generator")
    except TypeError:
        check(True, "field() needs the hive's generator (no default: a v1 hive's kind is never read as a factory's)")
    check(K.resolve_to(("@wants", "berth"), "labor", 1) == K.V1["wants"]["labor"] and
          K.resolve_to(("@wants", "berth"), "unknown", 1) == ("berth",) and K.resolve_to(("cradle",), "labor") == ("cradle",),
          "resolve_to: the doctrine's wants, else the defaults")
    check(K.recovery_for("air", 2) == ("cradle",) and K.recovery_for("plasma", 2) == ("cradle", "berth")
          and K.recovery_for("strain", 1) == ("cradle",), "recovery_for: by need and generator (a v2 berth takes no air)")
    jobs = {k: [c["job"] for c in K.chores_for(k, 2)] for k in V1_KINDS}
    check(jobs["frame"] == ["restart", "repair", "regrow", "service"] and jobs["dynamo"] == ["unjam", "repair", "regrow", "service"]
          and jobs["memory"] == ["repair", "regrow"] and jobs["nexus"] == ["wall", "repair", "regrow"],
          "chores_for(k, 2): the kind's own, then repair and regrow - and service where there is a sabotage verb")
    rep = {k: next(c for c in K.chores_for(k, 2) if c["job"] == "repair")["needs"] for k in ("dynamo", "memory", "frame")}
    check(rep["dynamo"].get("gems") == 1 and rep["memory"].get("silk") == 1 and set(rep["frame"]) == {"clotsilk", "plates"},
          "repair's materials: + a gem for the dynamo, + silk for the memory loom")
    check([c["job"] for c in K.chores_for("frame", 1)] == ["restart"] and K.chores_for("memory", 1) == [],
          "chores_for(k, 1): the v1 jobs only")
    check(K.kinds_making("reach", 2) == ("organ",) and K.kinds_making("power", 2) == ("dynamo",) and
          K.kinds_making("gel", 2) == ("vine",), "kinds_making(res, 2): reach, power, the vine's gel")
    for what, call in (("kinds_making", lambda: K.kinds_making("power")), ("flow_graph", lambda: K.flow_graph(None))):
        try:
            call()
            check(False, "%s() needs the hive's generator" % what)
        except TypeError:
            check(True, "%s() needs the hive's generator (no default, as field())" % what)
    check(tuple(k for k in K.draw_kinds() if k in V1_KINDS) == ("frame",), "draw_kinds(): of v1's, the frame (audit D6's budget)")
    check(K.will(None, "shield", 0.25) == 0.25 and K.will({"shield": 0.6}, "shield", 0.25) == 0.6 and
          K.will({"shield": 7}, "shield") == 1.0 and K.will({}, "shield", 0.25) == 0.0 and K.will({"shield": "x"}, "shield") == 0.0,
          "will(): her flag in the world (0..1), the background constant out of it")
    check(K.doctrine_wants("harvest", 2) == ("frame", "cocoon") and K.doctrine_wants("choir", 2) == ("organ",)
          and K.doctrine_wants("unknown", 2) is None, "doctrine_wants(d, 2): the doctrine's weighted kinds, never recovery")
    check(K.prefill_fav("labor", 2, {"dynamo": 2, "loom": 6}) == ("loom", "dynamo") and
          K.prefill_fav("labor", 2, {"dynamo": 9, "loom": 6}) == ("dynamo", "loom"),
          "prefill_fav(d, 2): the wanted kinds, the most built first")
    check(K.worst_need({"plasma": 0.5}) == "plasma" and K.worst_need({}) is None and K.worst_need({"bone": 0.7}) == "bone",
          "worst_need: the med field nearest its mark")
    fb = K.fallback_for({"plasma": 0.5}, {"fb": None}, "harvest", gen=2)
    check(fb[:2] == ("cradle", "berth") and "frame" not in fb and "cocoon" in fb,
          "fallback_for(gen 2): a drained woman to recovery first, never to a draw")
    check(K.fallback_for({}, {"fb": ["cradle"]}, "labor", gen=2) == ("cradle", "berth", "frame"),
          "fallback_for(gen 2): the order's own fallbacks, then the first stations")
    check(K.fallback_for({}, None, "harvest", gen=2, failing="air") == ("cradle",) and
          K.fallback_for({}, None, "harvest", gen=2, failing=True) == ("cradle", "berth"),
          "fallback_for(gen 2): a failing body to the recovery kinds for her vital only (no berth for air)")
    check(K.fallback_for({"plasma": 0.5}, {"fb": ["orchard"]}, "harvest", gen=1) == ("cradle", "frame", "cocoon", "berth"),
          "fallback_for(gen 1): v1's order - condition-blind as today, the order's fb unread")
    g = K.flow_graph(None, gen=2)
    old = {s: {r: [k for k in ks if k in V1_KINDS] for r, ks in g[s].items()} for s in g}
    check(old["makes"]["gems"] == ["frame"] and old["eats"]["crowns"] == ["loom", "dynamo"] and "_how" not in g["makes"],
          "flow_graph: the makes and eats graph")
    check(all(K.SPECS[k]["distressing"] for k in HOLDING) and not any(K.SPECS[k]["distressing"] for k in V1_KINDS
                                                                       if k not in HOLDING),
          "D8: every v1 holding kind counts toward the after-effect record (as today), the fixtures not")


# ====================================================================== the words of the rows
@guarded
def strings():
    sys.path.insert(0, os.path.join(ROOT, "tests"))
    spec = importlib.util.spec_from_file_location("lines_words", os.path.join(ROOT, "tests", "test_hollow_lines.py"))
    sexual = set()
    try:
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        sexual = set(m.SEXUAL) | set(m.NOT_GIRLS)
    except Exception:
        pass
    # (each the start of a word, as test_hollow_lines.py scans: "arous" is not in "carousel", nor "rape" in "scraper")
    heads = ("sex", "naked", "nude", "breast", "genital", "erotic", "arous", "lust", "seduc", "undress", "strip her", "grope", "molest",
             "rape", "breed", "pregnan", "womb(?!at)", "ovar", "fertil", "egg", "larva", "lactat", "caul(?!dron|k)", "implant")
    forb = re.compile(r"\b(?:%s)" % "|".join(heads))
    texts = []
    for k, r in K.SPECS.items():
        rows = [r] + ([dict(r, **r["v2"])] if r["v2"] else [])
        for x in rows:
            texts += [x["name"], x["label"], x["noun"], x["describe"], x.get("free_label") or "", x["block"]["label"]]
            texts += list(x["alien"] or ())
            texts += [w for e in x["exit"] for w in (e[2],)]
            if x["mind"]:
                texts += list(x["mind"]["reads"].values()) + list(x["mind"]["words"].values())
    bad = []
    for t in texts:
        low = t.lower()
        words = set(re.findall(r"[a-z]+", low))
        if words & sexual or forb.search(low):
            bad.append(t)
    check(not bad and len(texts) > 40, "the rows' words pass the content scans (%d strings; %s)" % (len(texts), bad[:3] or "none"))
    caught = [w for w in (re.sub(r"\(.*\)", "", h) for h in heads) if forb.search("the %s," % w) and forb.search("%sing" % w)]
    let = ("grading carousel", "a cluster of drapes", "the scraper", "caulked seams", "the cauldron", "a wombat", "leggings", "novary")
    check(len(caught) == len(heads) and not [t for t in let if forb.search(t)],
          "... words by their beginnings: every one of the %d is caught by itself and with an ending, and %s are no hits"
          % (len(heads), ", ".join(let[:4])))


# ================================================= the factory's 33 and the Works' nine in the shared registries (WP-31, WAYS0)
def _text(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


@guarded
def factory_shared():
    """Each of the 33 and of the Works' nine, stub or live: its row, its class in its own module, its words, its test
    module, its client entry and pose, its anchor's painting, its page - all there, saying the same as the generator's
    table and the allocator's model.  The Works' nine differ in this: their eight machines hold nobody and have no word
    module, and the table and the model are held to a row from the day they know the kind (they know every one of the 33)."""
    from sentient.hollow import devices as D
    from sentient.hollow import dev_basic as DB
    from sentient.hollow import klines as KL
    from sentient.hollow.hive2 import table as T
    from sentient.world import blocks as B
    model = json.loads(_text("tests", "data", "registry47_model.json"))["kinds"]
    tiers = {k: t for t, ks in (("A", T.TIER_A), ("B", T.TIER_B), ("C", T.TIER_C)) for k in ks}
    # (which aggregator lists a kind: plan.md Appendix B's table, in the selection's order)
    group = {k: "fold" if i < 12 else "works" if i < 22 else "engine" if i < 30 else "every" for i, k in enumerate(FACTORY)}
    group.update((k, "yard") for k in WORKS)
    listed = {g: re.findall(r"^import \* as (\w+) from './kind_(\w+)\.js';$",
                            _text("web", "js", "hollow", "kinds_%s.js" % g), re.M)
              for g in ("fold", "works", "engine", "every", "yard")}
    poses = re.findall(r"^import './pose_(\w+)\.js';$", _text("web", "js", "hollow", "poses_all.js"), re.M)
    # (the anchors' paintings: each kind's sigil, and what the sigil is let into when the anchor is no carpet)
    paint = _text("web", "js", "textures.js")
    paint = paint[paint.index("\nconst HDEV_SIGIL = {"):paint.index("\nP.hdev_top = ")]
    sigils = set(re.findall(r"^  (\w+)\(sh\) \{", paint, re.M))
    painted = dict(re.findall(r"\b(\w+): \['(\w+)', '\w+'\]", paint))
    check(len(sigils) > 40 and "socket" in sigils and painted.get("socket") == B.BY_NAME["hollow_socket"]["shape"],
          "the anchors' paintings read (%d sigils), the socket's among them" % len(sigils))
    # (somebody speaks from every one of the 33 - of the three that hold nobody, those who hear them; of the Works, the litter)
    wordy = FACTORY + tuple(k for k in WORKS if K.SPECS[k]["holds"])
    check(set(KL.KINDS) == set(wordy) and len(KL.KINDS) == 34, "klines.KINDS lists the 33 word modules and the litter's, once each")
    check({g: len(v) for g, v in listed.items()} == {"fold": 12, "works": 10, "engine": 8, "every": 3, "yard": 9} and
          all(a == b for v in listed.values() for a, b in v), "the five client aggregators import their kinds: %s"
          % ", ".join("%s %d" % (g, len(v)) for g, v in listed.items()))
    check([b for _, b in listed["yard"]] == list(WORKS), "kinds_yard.js lists the Works in the registry's order")
    check(poses == [k for k in LATER if K.SPECS[k]["holds"]], "poses_all.js imports the pose of every kind that holds "
          "anyone, in the registry's order (%d)" % len(poses))
    check(set(FACTORY) <= set(model) and set(FACTORY) <= set(T.KIND_SHAPE), "the allocator's model and the layout know the 33")
    n_live = {True: 0, False: 0}
    for k in LATER:
        r, kind, m, ours = K.SPECS[k], D.KINDS.get(k), model.get(k), k in FACTORY
        n_live[ours] += r["live"]
        bad = []

        def want(ok, what):
            if not ok:
                bad.append(what)
        # who and what it is
        want(r["gen"] == (2,) and r["module"] == "dev_" + k, "gen %s, module %s" % (r["gen"], r["module"]))
        want(r["noun"].startswith("the ") and r["name"] == r["label"] and r["block"]["label"].startswith(r["name"]),
             "its names differ")
        want(r["alien"] and len(r["alien"]) == 2 and all(r["alien"]), "no alien designation and its meaning")
        want(60 <= len(r["describe"]) <= 420 and r["describe"].endswith("."), "a describe of %d characters" % len(r["describe"]))
        want(bool(r["st"]) and bool(r["hall"]) and bool(r["deck"]), "no st, hall or deck")
        want(r["holds"] == (r["slots"] > 0), "%d places, and %s" % (r["slots"], "it holds" if r["holds"] else "it holds nobody"))
        want(ours or r["holds"] == (k == "litter"), "of the Works only the litter carries anyone")
        # the generator's table and the allocator's model
        if ours or k in T.KIND_SHAPE:
            want(T.KIND_SHAPE.get(k) == r["block"]["shape"], "the layout draws a %s" % T.KIND_SHAPE.get(k))
            want(T.slots(k) == r["slots"], "%d places, the layout %d" % (r["slots"], T.slots(k)))
            want(tiers.get(k) == r["tier"], "tier %s, the layout's %s" % (r["tier"], tiers.get(k)))
            few = [(z, d) for z in T.SIZES for d in T.DOCTRINES if T.count(k, z, d) < 1]
            want(not few if ours else len(few) < len(T.SIZES) * len(T.DOCTRINES), "no hive %s has one" % (few[:1],))
        if ours or m is not None:
            off = [f for f in ("slots", "holds", "capacity", "crowned", "care", "distressing", "tier") if m[f] != r[f]]
            want(not off, "the allocator's model differs: %s" % ", ".join("%s %r" % (f, m[f]) for f in off))
        # its class: its own module's, the row's values
        want(type(kind).__module__ == "sentient.hollow.dev_" + k, "registered from %s" % type(kind).__module__)
        off = [a for a in DB.ROW_ATTRS if getattr(kind, a) != r[a]]
        off += [a for a in DB.BODY_ATTRS if r["body"] and getattr(kind, a) != r["body"][a]]
        want(not off, "its class differs from its row: %s" % ", ".join(off))
        # its words, its tests
        tables = ("LINES", "THOUGHTS", "PERSONA", "WORDS", "PAINS", "DONE", "LOG")
        if k in wordy:
            w = importlib.import_module("sentient.hollow.klines." + k)
            words = {a: getattr(w, a, "missing") for a in tables}
            want("missing" not in [x for x in words.values() if isinstance(x, str)], "a word table missing")
        else:
            words = {a: {} for a in tables}
            want(not os.path.exists(os.path.join(ROOT, "sentient", "hollow", "klines", k + ".py")),
                 "a word module nothing loads (klines.KINDS): a machine that holds nobody has none")
        fns = {f.name: len(f.args.args) for f in ast.parse(_text("tests", "kinds", k + ".py")).body
               if isinstance(f, ast.FunctionDef)}
        want(fns.get("checks") == 1, "tests/kinds/%s.py has no checks(ctx)" % k)
        # its client entry and pose, its anchor's painting, its page
        want((k, k) in listed[group[k]], "kinds_%s.js does not list it" % group[k])
        want("export default" in _text("web", "js", "hollow", "kind_%s.js" % k), "kind_%s.js exports no entry" % k)
        pose = os.path.join("web", "js", "hollow", "pose_%s.js" % k)
        if r["holds"]:
            names = {r["pose"]} if isinstance(r["pose"], str) else set(r["pose"])
            js = _text(pose)
            want(all(re.search(r"registerPose\(\s*'%s'" % n, js) for n in names),
                 "pose_%s.js does not register %s" % (k, sorted(names)))
        else:
            want(not os.path.exists(os.path.join(ROOT, pose)), "a fixture with a pose module")
        want(k in sigils, "no sigil of its own on its anchor (textures.js)")
        want(painted.get(k, "carpet") == r["block"]["shape"], "its anchor is painted as a %s" % painted.get(k, "carpet"))
        page = _text("docs", "hollow-kinds", k + ".md")
        want(page.startswith("# %s (`%s`)\n" % (r["name"], k)), "its page's title is not '%s (`%s`)'" % (r["name"], k))
        # a stub is empty and says so; a live kind is written
        if not r["live"]:
            want(not any(words.values()), "a stub with words: %s" % ", ".join(a for a, x in words.items() if x))
            want("\nStatus: planned" in page, "its page does not say that it is planned")
            want(r["mind"] is None and not r["verbs"], "a stub with a mind or verbs")
        else:
            want("\nStatus: planned" not in page, "its page still says that it is planned")
            want(getattr(kind, "controls", None) is not None and r["verbs"], "no controls table, no verbs")
            if r["holds"]:
                keys = ["%s.%s" % (r["mind"]["line_kind"] or k, x) for x in r["mind"]["lines"]]
                gone = [x for x in keys if len(words["LINES"].get(x, ())) < 4 or len(words["THOUGHTS"].get(x, ())) < 3]
                want(not gone, "line keys without 4 lines and 3 thoughts: %s" % gone[:4])
                want(words["PERSONA"] and words["PAINS"] and words["WORDS"], "no persona, pains or mode words")
                unread = [f for f in r["mind"]["will"].values() if f not in r["mind"]["readers"]]
                want(not unread, "will flags nothing reads: %s" % unread)
        check(not bad, "%s (%s): row, class, words, tests, client, pose and page agree (%s)"
              % (k, "live" if r["live"] else "a stub", "; ".join(bad) or "tier %s, %s" % (r["tier"], "%d places" % r["slots"]
                                                                                           if r["holds"] else "a fixture")))
    check(K.live_kinds() == tuple(k for k in ALL_KINDS if K.SPECS[k]["live"]) and K.live_kinds()[:14] == V1_KINDS,
          "the live kinds: v1's 14, %d of the factory's 33 and %d of the Works' nine" % (n_live[True], n_live[False]))


# ====================================================================== what the machines give a hand (integration 3.6)
@guarded
def factory_items():
    from sentient.items import items as IT
    from sentient.hollow import economy as EC
    drawn = set(re.findall(r"^D\.(\w+)\s*=", _text("web", "js", "sprites.js"), re.M))
    check(len(drawn) > 20, "the browser's item drawings read (%d)" % len(drawn))
    for key, does in ITEMS_3_6.items():
        it = IT.ITEMS.get(key)
        bad = []
        if it is None:
            check(False, "%s is an item" % key)
            continue
        sp = it.get("sprite") or {}
        if sp.get("t") not in drawn:
            bad.append("no drawing %r in sprites.js" % (sp.get("t"),))
        if not {"hollow", "alien"} <= set(it.get("tags") or ()):
            bad.append("tags %s" % (it.get("tags"),))
        got = tuple(e[0] for e in ((it.get("potion") or {}).get("effects") or ())) + (("food",) if it.get("food") else ())
        if got != does:
            bad.append("it does %s to a person, not %s" % (got or "nothing", does or "nothing"))
        if it.get("weapon") or it.get("armor") or it.get("tool"):
            bad.append("a weapon, armour or tool")
        check(not bad, "%s: %s, drawn, %s (%s)" % (key, it.get("name"), " and ".join(does) or "of no use on a person",
                                                   "; ".join(bad) or it.get("cat")))
    off = sorted(set(ITEMS_3_6) - set(EC.LOOT)) + \
        sorted(k for k in EC.LOOT if k not in IT.ITEMS and k not in ("gems", "geodes"))
    check(not off, "the ledger's loot table (economy.LOOT) takes each of the 13 from the hive, and gives nothing that is no "
          "item (%s)" % (off or "%d kinds of loot" % len(EC.LOOT)))


# ====================================================================== the tools that write from the registry
def _tool(name):
    """tools/<name>.py as a module (tools is no package); its main(argv) is what the command line calls."""
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "tools", name + ".py"))
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)

    def run(*argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = tool.main(list(argv))
        return rc, buf.getvalue().strip()
    return tool, run


# ====================================================================== R-9: docs/hollow.md's tables of every kind
@guarded
def docs_index():
    tool, run = _tool("hollow_docs")
    page = _text("docs", "hollow.md")
    there, now = tool.found(page), tool.tables()        # (ValueError, a failure, if a table's marks are not there once)
    lines = {n: t.split("\n") for n, t in there.items()}
    wrong = [n for n in tool.NAMES if lines[n][:2] != now[n].split("\n")[:2]]
    check(not wrong and len(there) == 5, "docs/hollow.md holds the registry's five tables, each with this tool's columns%s"
          % (": not %s" % ", ".join(wrong) if wrong else ""))

    def named(n, column=0):
        """The kinds (or poses) a table's lines are for: the code word in that column, linked to its page or not."""
        cells = [re.split(r"(?<!\\)\|", ln)[1 + column].strip() for ln in lines[n][2:]]
        got = [re.match(r"\[?`(\w+)`(?:\]\((\S+)\))?$", c) for c in cells]
        return [m.group(1) if m else c for m, c in zip(got, cells)], [m.group(2) for m in got if m and m.group(2)]
    for n in ("kinds", "state", "economy"):
        keys, links = named(n)
        check(keys == list(K.SPECS), "R-9: the page's %s table has every kind's line, once, in the registry's order (%d)%s"
              % (n, len(keys), "" if keys == list(K.SPECS) else
                 "; missing %s, unknown %s" % (sorted(set(K.SPECS) - set(keys)), sorted(set(keys) - set(K.SPECS)))))
        lost = [x for x in links if not os.path.isfile(os.path.join(ROOT, "docs", *x.split("/")))]
        check(not lost and len(links) >= len(LATER), "its links lead to the kinds' own pages (%d%s)"
              % (len(links), "; no page: %s" % lost if lost else ""))
    keys = named("chores")[0]
    check(set(keys) <= set(K.SPECS) and keys, "the chores table names kinds of the registry alone (%d lines)" % len(keys))
    m = re.search(r"^### `hold\.k` kinds and poses\n(.*?)^## ", page, re.S | re.M)
    said = set(re.findall(r"^\| `(\w+)` \|", m.group(1), re.M)) if m else set()
    poses = {p for r in K.SPECS.values() if r["holds"]
             for p in ((r["pose"],) if isinstance(r["pose"], str) else r["pose"])}
    check(poses and poses <= said, "R-9: the hold.k section has a line for every pose a held body takes (%d)%s"
          % (len(poses), "; not %s" % sorted(poses - said) if poses - said else ""))
    late = tool.behind(page, now)
    print("     the tables' numbers: %s" % (", ".join("%s is behind the rows in %d line(s)" % x for x in late) +
                                            " (tools/hollow_docs.py --out writes the page anew)" if late else "the rows'"))
    rc, told = run("--check")
    check(rc == (1 if late else 0) and all(n in told for n, _ in late),
          "tools/hollow_docs.py --check says the same (exit %d)" % rc)

    def outside(text):
        for n in tool.NAMES:
            a, b = tool.marks(n)
            text = text[:text.index(a) + len(a)] + text[text.index(b):]
        return text
    new = tool.written(page, now)
    check(not tool.behind(new, now) and outside(new) == outside(page) and tool.written(new, now) == new,
          "the page it writes has the rows' tables, and not a letter changed around them")
    with tempfile.TemporaryDirectory(prefix="wp31_docs_") as scratch:
        out = os.path.join(scratch, "fresh")
        rc, told = run("--out", out)
        names = sorted(os.listdir(out)) if os.path.isdir(out) else []
        wrote = {n: open(os.path.join(out, n), encoding="utf-8").read() for n in names}
    check(rc == 0 and names == ["hollow.md", "hollow_tables.md"] and wrote["hollow.md"] == new and
          tool.found(wrote["hollow_tables.md"]) == now,
          "tools/hollow_docs.py --out <scratch> writes that page, and its tables alone")
    for where in (os.path.join(ROOT, "docs", "should_not_exist"), ROOT):
        rc, told = run("--out", where)
        check(rc == 2 and "refused" in told and not os.path.exists(os.path.join(where, "hollow_tables.md")),
              "it writes nothing inside the repository (%s: exit %d)" % (os.path.relpath(where, ROOT), rc))
    broken = page.replace(tool.marks("poses")[1], "", 1)
    try:
        tool.written(broken, now)
        check(False, "a page that lost a mark is refused - it was written")
    except ValueError as e:
        check("poses" in str(e), "a page that lost a mark is refused (%s)" % str(e)[:60])


# ====================================================================== R-12: the dump
@guarded
def dump_roundtrip():
    d = K.dump()
    check(json.loads(json.dumps(d)) == d and set(d) == set(ALL_KINDS), "dump(): JSON that round-trips, every kind")
    check(d["frame"]["exit"][0] == [[["med.plasma", ">=", 0.55]], ["cradle", "berth"], "drained"]
          and d["loom"]["v2"]["session"] == {"kind": "shift"} and d["frame"]["block"]["rgb"] == [34, 40, 36],
          "dump(): tuples as lists, the v2 overrides kept")
    scratch = tempfile.TemporaryDirectory(prefix="wp03_dump_")      # (gone with the section, whatever fails in it)
    out_dir = scratch.name
    out = os.path.join(out_dir, "kindspec.json")
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    p = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "dump_kindspec.py"), "--out", out],
                       cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
    ok = p.returncode == 0 and os.path.isfile(out)
    got = json.load(open(out, encoding="utf-8")) if ok else {}
    # (a kind's panel writes its verbs and effects into its row when its class loads, panel.compile_controls: they are in
    # this process's rows, and not in the tool's, which reads the rows alone)
    from sentient.hollow import devices as D
    panels = {k for k in K.SPECS if getattr(D.KINDS.get(k), "controls", None) is not None}
    off = sorted({"%s.%s" % (k, f) for k in set(got) | set(d) for f in set(got.get(k) or ()) | set(d.get(k) or ())
                  if (got.get(k) or {}).get(f) != (d.get(k) or {}).get(f)
                  and not (k in panels and f in ("verbs", "effects"))})
    check(ok and not off, "tools/dump_kindspec.py --out <scratch>/kindspec.json: valid JSON equal to dump(), but for what "
          "%d kinds' panels add as the game loads (%s)" % (len(panels), off[:6] or p.stdout.strip() or p.stderr.strip()[-200:]))
    # the refusals, in-process (the tool's main(argv); the standalone run above proves it runs on its own)
    _, run = _tool("dump_kindspec")
    inside = os.path.join(ROOT, "tests", "data", "should_not_exist.json")
    rc, said = run("--out", inside)
    check(rc == 2 and not os.path.exists(inside) and "refused" in said,
          "a path inside the repository is refused (exit 2, nothing written)")
    rc, said = run("--out", ROOT)
    check(rc == 2 and not os.path.exists(os.path.join(ROOT, "kindspec.json")),
          "the repository's root as the out directory is refused too")
    other = os.path.join(out_dir, "other_checkout")
    os.makedirs(os.path.join(other, ".git"))
    rc, said = run("--out", os.path.join(other, "sub", "dir") + os.sep)
    check(rc == 2 and not os.path.exists(os.path.join(other, "sub")),
          "a path inside any other git working tree (a checkout above a worktree) is refused, nothing written")
    target = os.path.join(out_dir, "fresh", "nested") + os.sep
    rc, said = run("--out", target)
    check(rc == 0 and json.load(open(os.path.join(target, "kindspec.json"), encoding="utf-8")) == d,
          "an out path ending in a separator is a directory (made, kindspec.json in it)")


# ====================================================================== a clean import
@guarded
def clean_import():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    code = ("import json, sys; import sentient.hollow.kindspec as K; "
            "print(json.dumps(sorted(m for m in sys.modules if m.startswith('sentient'))))")
    p = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
    mods = json.loads(p.stdout.strip().splitlines()[-1]) if p.returncode == 0 else ["<failed: %s>" % p.stderr[-200:]]
    allowed = {"sentient", "sentient.hollow", "sentient.hollow.kindspec", "sentient.hollow.kspec"} | \
              {"sentient.hollow.kspec." + k for k in ALL_KINDS}
    extra = [m for m in mods if m not in allowed]
    check(not extra and "sentient.hollow.kindspec" in mods,
          "kindspec in a clean interpreter loads nothing of the game but its rows (%d modules%s)"
          % (len(mods), ("; extra: %s" % extra[:6]) if extra else ""))


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].lstrip("-").isdigit() else 20261214
    print("seed %d" % seed)
    t0 = time.time()

    def suite():
        shared_numbers()
        rows_validate()
        block_pin()
        validator_refusals()
        mind_refusals()
        dsl_semantics()
        compiled_equals_test(seed)
        todays_values()
        v1_tables(seed)
        other_sites(seed)
        gallery_rested()
        r1_r2_r10()
        dt, share = processor(lambda: r11_world(seed))
        check(share < R11_SHARE, "R-11's fixture hives take under %d times the fixed work (%.1f: %.2f s of the processor)"
              % (R11_SHARE, share, dt))
        accessors()
        strings()
        factory_shared()
        factory_items()
        docs_index()
        dump_roundtrip()
        clean_import()
    t1 = time.process_time()
    from sentient.hollow import devices                     # noqa: F401  (the game's modules, every kind's class with them)
    t1 = time.process_time() - t1
    dt, share = processor(suite)
    check(share < SUITE_SHARE, "the suite takes under %d times the fixed work (%.1f: %.2f s of the processor, after %.2f s of "
          "loading the game)" % (SUITE_SHARE, share, dt, t1))
    print("\n%d failure(s)  (%.1f s)" % (len(FAILS), time.time() - t0))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
