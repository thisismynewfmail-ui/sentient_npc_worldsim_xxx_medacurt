"""Writes the 33 stub kinds of the factory into a worktree (WP-31, half one).

    python3 -B gen_stubs.py <worktree> [rows|dev|klines|tests|js|poses|docs|lists ...]      (nothing named: everything)

One place for the data (stub_data.py), one template a file: every stub is written the same way, and a rerun writes the
same bytes.  The hand-written files it edits (blocks.py, items.py, the aggregators, the package lists) are patched once,
between lines that are there - never rewritten."""
import json
import os
import re
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import stub_data as S                       # noqa: E402

class _B(dict):
    def __missing__(self, k): return _B()
    def __str__(self): return "(blank)"
    def split(self, *a): return ["(blank)"]
    def replace(self, *a): return "(blank)"
    def strip(self, *a): return "(blank)"
SEL = _B()
KEYS = [r[0] for r in S.IDENT]
FIRST = 485
FIELDS = ("key", "label", "shape", "rgb", "light", "deck", "tier", "slots", "capacity", "posture", "cls", "wp", "agg")
KIND = {r[0]: dict(zip(FIELDS, r), id=FIRST + i) for i, r in enumerate(S.IDENT)}
CLIENT_SEC = {k: "6.%d" % (i + 1) for i, k in enumerate(KEYS)}
CTL_SEC = {}
for _i, _k in enumerate(("carousel", "tally", "shelfward", "censer", "carillon", "lavage", "drover", "consoler", "mimic", "lexicon",
                         "ignition", "lung")):
    CTL_SEC[_k] = "4.1.%d" % (_i + 1)
for _i, _k in enumerate(("orrery", "spinneret", "thorn", "bellows", "bloom", "orchard", "arbour", "inmost", "lattice", "murmur")):
    CTL_SEC[_k] = "4.2.%d" % (_i + 1)
for _i, _k in enumerate(("galvanic", "stepmill", "galley", "yoke", "palate", "somnarium", "mindseye", "mirrorhands", "throatway", "vigil",
                         "ganglion")):
    CTL_SEC[_k] = "4.3.%d" % (_i + 1)
DECKS = {0: "the surface", 1: "the Fold", 2: "the Sanguine Works", 3: "the Engine Deck"}
W = 120


def name(k):
    return S.NAMES.get(k, KIND[k]["label"])


def low(s):
    """'Haem Orrery' -> 'haem orrery', every word."""
    return " ".join(w[:1].lower() + w[1:] for w in s.split(" ")).replace("'s-Eye", "'s-eye")


def pystr(text, indent, first, last=","):
    """A long string as adjacent literals in the repository's way: `first` is what stands before the first quote."""
    assert '"' not in text, text
    lines, room = [], W - indent - 2 - len(last)
    words, cur = text.split(" "), ""
    for w in words:
        if len(cur) + len(w) + 1 > room and cur:
            lines.append(cur + " ")
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    lines.append(cur)
    out = []
    for i, ln in enumerate(lines):
        pre = first if i == 0 else " " * indent
        out.append('%s"%s"%s' % (pre, ln, last if i == len(lines) - 1 else ""))
    return "\n".join(out)


def num(v):
    if isinstance(v, bool):
        return repr(v)
    if isinstance(v, int):
        return str(v)
    s = repr(float(v))
    return s


def pydict(d):
    return "{%s}" % ", ".join('"%s": %s' % (a, num(b)) for a, b in d.items())


def pytup(t):
    if len(t) == 0:
        return "()"
    body = ", ".join(('"%s"' % x if isinstance(x, str) else str(x)) for x in t)
    return "(%s%s)" % (body, "," if len(t) == 1 else "")


def wrapped(items, indent, first):
    """key=value pieces laid on lines of at most W columns."""
    out, cur = [], first
    for i, it in enumerate(items):
        piece = it + ","
        if len(cur.strip()) and cur.strip() != first.strip() and len(cur) + 1 + len(piece) > W:
            out.append(cur)
            cur = " " * indent + piece
        elif cur == first:
            cur = cur + piece
        else:
            cur = cur + " " + piece
    out.append(cur)
    return "\n".join(out)


def wdict(label, d, indent=4):
    """label={...}, broken over lines when it is long."""
    one = "%s%s=%s," % (" " * indent, label, pydict(d))
    if len(one) <= W:
        return one
    pre = "%s%s={" % (" " * indent, label)
    out, cur = [], pre
    items = list(d.items())
    for i, (a, b) in enumerate(items):
        p = '"%s": %s%s' % (a, num(b), ", " if i < len(items) - 1 else "},")
        if len(cur) + len(p.rstrip()) > W:
            out.append(cur.rstrip())
            cur = " " * len(pre) + p
        else:
            cur += p
    out.append(cur)
    return "\n".join(out)


# ------------------------------------------------------------------------------------------------- kspec/<key>.py
ECON_NOTE = {
    "carousel": "a woman graded: an entry in the ledger, a grade, a band; town-dust a newcomer, reflex and anatomy a new subject. "
                "Under torque 0.3 a Keeper turns it at a third of the pace",
    "tally": "what the bands tell it",
    "shelfward": "the springs' wind a woman moving; sap a grille lift. Her gel and water are the wards' care draw, not the tier's",
    "censer": "while it breathes; a charge of resin is four breaths",
    "carillon": "a grille opened by a call",
    "lavage": "the floor; its vapour and its air are dry, and it draws no water",
    "drover": "the boom; her tone is her body's own, no resource of the hive",
    "consoler": "a voice the Echo Cistern keeps is read, never used up",
    "mimic": "her town's words are read, never used up",
    "lexicon": "things sorted a game hour: food, tools, medicine and coin go where the tray sends them, by their number",
    "ignition": "a woman on a pedestal, times how calm she is; the belt needs torque 0.3",
    "lung": "a pacer",
    "orrery": "1 unit is 100 ml of packed cells",
    "spinneret": "a bobbin takes 20 ml of ichor",
    "thorn": "the press: 3 doses times her titre in 3 hours; the fever's heat; town-dust a dose. Air alone fans her",
    "bellows": "ml of ichor; the water is what the draw takes, given back at her lips",
    "bloom": "a cycle",
    "orchard": "a couch; haem a transfusion",
    "arbour": "medicine learned with a healer at the board; geodes a fracture, clot-silk a dressing, ichor a cast, medicine an injury",
    "inmost": "flow and temper at their full; it moves the engine deck's waste heat and uses none",
    "lattice": "a mind in the ring; the towns and roads the hive knows are read, never used up",
    "murmur": "each deck its veins reach",
    "galvanic": "a closed cell; lumen from what the decks leave over; salt and water a running string, the charge a restart",
    "stepmill": "a climber; the crown she wears is lent, not used up",
    "galley": "a rower; the crown she wears is lent, not used up",
    "yoke": "a beam with both ends worked",
    "palate": "four items digested a game hour; the taster's face teaches gel_q and home",
    "somnarium": "",
    "mindseye": "a tool a design",
    "mirrorhands": "",
    "throatway": "pneuma a trip, sap a dock, a plate every 40 trips",
    "vigil": "her light; the water is her spout's",
    "ganglion": "",
}


def comment(text, indent=4):
    return "\n".join("%s# %s" % (" " * indent, ln) for ln in textwrap.wrap(text, W - indent - 2))


def row_py(k):
    d = KIND[k]
    draw, idle, shed, makes, eats, stores, heat, mult, tray = S.ECON[k]
    holds = d["slots"] > 0
    L = []
    head = ("KindSpec row: the %s, a stub until %s (sentient/hollow/kindspec.py; identity, place and block from "
            "integration.md 2.1 and layout.md 8.5, the tile's keys from integration.md 2.2, the economy from "
            "economy_minds.md R2 and integration.md 2.3).  Plain data." % (name(k), "WP-" + d["wp"]))
    L.append('"""' + "\n".join(textwrap.wrap(head, W - 3, break_long_words=False, fix_sentence_endings=False)).replace(". Plain data", ".  Plain data") + '"""')
    L.append("")
    L.append("ROW = dict(")
    L.append(wrapped(['key="%s"' % k, 'name="%s"' % name(k), 'label="%s"' % name(k), 'noun="the %s"' % low(name(k))], 4, "    "))
    L.append(pystr(S.DESCRIBE[k], 13, "    describe="))
    L.append(wrapped(['alien=("%s", "%s")' % S.ALIEN[k], "gen=(2,)", 'tier="%s"' % d["tier"], 'module="dev_%s"' % k, "hooks=()"], 4, "    "))
    halls = S.HALLS[k]
    deck_hall = "    deck=%s, hall=%s," % (pytup(d["deck"]), pytup(halls))
    if len(deck_hall) <= W:
        L.append(deck_hall)
    else:
        L.append("    deck=%s," % pytup(d["deck"]))
        pre, cur, out = "    hall=(", "    hall=(", []
        for i, h in enumerate(halls):
            p = '"%s"%s' % (h, ", " if i < len(halls) - 1 else "),")
            if len(cur) + len(p.rstrip()) > W:
                out.append(cur.rstrip())
                cur = " " * len(pre) + p
            else:
                cur += p
        out.append(cur)
        L.append("\n".join(out))
    L.append('    block={"id": %d, "label": "%s", "shape": "%s", "rgb": %s, "light": %d},'
             % (d["id"], d["label"], d["shape"], d["rgb"], d["light"]))
    pose = S.POSES.get(k, k) if holds else None
    p = "None" if pose is None else ('"%s"' % pose if isinstance(pose, str) else pytup(pose))
    it = ["slots=%d" % d["slots"], "holds=%s" % holds, "capacity=%s" % d["capacity"], "pose=%s" % p,
          "crowned=%s" % (k in S.CROWNED), "care=%s" % (k in S.CARE)]
    if holds:
        it.append('free_label="%s"' % S.FREE[k])
    L.append(wrapped(it, 4, "    "))
    L.append("    draw=%s, idle=%s, shed=%s," % (num(draw), num(idle), shed))
    if ECON_NOTE[k]:
        L.append(comment(ECON_NOTE[k]))
    e1 = "    makes=%s, eats=%s, stores=%s, heat=%s," % (pydict(makes), pydict(eats), pydict(stores), num(heat))
    if len(e1) <= W:
        L.append(e1)
        L.append("    mult=%s, tray=%s," % (pytup(mult), pydict(tray)))
    else:
        L.append(wdict("makes", makes))
        L.append("    eats=%s, stores=%s, heat=%s," % (pydict(eats), pydict(stores), num(heat)))
        L.append("    mult=%s, tray=%s," % (pytup(mult), pydict(tray)))
    L.append(wdict("st", S.ST[k]))
    if holds:
        L.append('    body={"posture": "%s"},' % d["posture"])
    wants = [x for x in ("harvest", "labor", "archive", "transport", "choir") if k in S.WANTS[x]]
    L.append('    doctrine={"wants": {%s}, "gate": None},' % ", ".join('"%s": 1.3' % x for x in wants))
    L.append("    live=False, distressing=%s," % (holds and k not in S.CALM))
    L.append(")")
    return "\n".join(L) + "\n"


# ------------------------------------------------------------------------------------------------- dev_<key>.py
def dev_py(k):
    d = KIND[k]
    doc = ("The %s (docs/hollow-kinds/%s.md; %s): a stub.  Its row, kspec/%s.py, is not live, so no hive builds one; this "
           "module only registers the bones every kind starts from, so that the devices and the registry name the same "
           "kinds.  The package writes the kind here and sets its row live." % (name(k), k, "WP-" + d["wp"], k))
    return '''"""%s"""
from .dev_basic import from_spec
from .devices import Kind, register


@register
@from_spec
class %s(Kind):
    kind = "%s"
''' % ("\n".join(textwrap.wrap(doc, W - 3)).replace(". Its", ".  Its").replace(". The package", ".  The package"), k.capitalize(), k)


# ------------------------------------------------------------------------------------------------- klines/<key>.py
def klines_py(k):
    d = KIND[k]
    who = "what she says and thinks in it, and the panel's answers" if d["slots"] else "what is said and thought near it, and the panel's answers"
    doc = ("The %s's words (sentient/hollow/klines/__init__.py has the format): %s.  A stub: empty until %s writes them."
           % (name(k), who, "WP-" + d["wp"]))
    return '''"""%s"""

LINES = {}
THOUGHTS = {}
PERSONA = None
WORDS = {}
PAINS = None
DONE = {}
LOG = {}
''' % "\n".join(textwrap.wrap(doc, W - 3)).replace(". A stub", ".  A stub")


# ------------------------------------------------------------------------------------------------- tests/kinds/<key>.py
def tests_py(k):
    d = KIND[k]
    doc = ("What is the %s's alone (docs/factory-design/design/plan.md, WP-%s; tests/test_hollow_kind.py runs it after its "
           "own checks of every kind).  A stub: nothing yet." % (name(k), d["wp"]))
    return '''"""%s"""


def checks(ctx):
    return []
''' % "\n".join(textwrap.wrap(doc, W - 3)).replace(". A stub", ".  A stub")


# ------------------------------------------------------------------------------------------------- web/js/hollow/kind_<key>.js
def jscomment(text):
    return "\n".join("// " + ln for ln in textwrap.wrap(text, W - 3))


def kind_js(k):
    d = KIND[k]
    deck = "null" if len(d["deck"]) > 1 else str(d["deck"][0])
    pose = S.POSES.get(k, k)
    pj = "null" if not d["slots"] else ("'%s'" % pose if isinstance(pose, str) else "[%s]" % ", ".join("'%s'" % x for x in pose))
    text = ("The %s (docs/hollow-kinds/%s.md; WP-%s, CLIENT %s): stubKind's placeholder over its anchor until the package "
            "draws it. No hive builds one while its row is not live." % (name(k), k, d["wp"], CLIENT_SEC[k]))
    return "%s\nimport { stubKind } from './kinds_common.js';\n\nexport default stubKind('%s', { shape: '%s', deck: %s, tier: '%s', slots: %d, pose: %s });\n" % (
        jscomment(text), k, d["shape"], deck, d["cls"], d["slots"], pj)


# ------------------------------------------------------------------------------------------------- web/js/hollow/pose_<key>.js
STAND = "stand(p); arms(p, 0.1, 0.08);"
REST = "restArms(p, 0.3, 0.1, 1.25);"
POSE = {     # helpers imported, the pose's body, what else the definition says
    "carousel": (("stand", "arms"), ["stand(p); arms(p, 0.14, 0.1);", "o.look = false; o.follow = true;"], []),
    "shelfward": (("floorSit",), ["floorSit(p, C.B, o, C.px);"], []),
    "lavage": (("walkLegs", "arms"), ["walkLegs(p, C.m, 0.2, 0.55); arms(p, 0.07, 0.12);", "p.shRX = 0.22; p.shRZ = 0.14; p.elR = 0.25;", "o.follow = true;"],
               ["speed: 0.25"]),
    "drover": (("walkLegs", "arms"), ["walkLegs(p, C.m, 0.38, 0.7); arms(p, 0.08, 0.15);", "p.shRX = 0.35; p.shRZ = 0.2; p.elR = 0.3;", "o.follow = true;"],
               ["speed: 0.9"]),
    "consoler": (("seat", "restArms"), ["seat(p, C.B, o, C.px); restArms(p, 0.3, 0.06, 1.25);", "p.shLY = -0.3; p.shRY = 0.3;"], []),
    "mimic": (("seat", "restArms"), ["seat(p, C.B, o, C.px); " + REST], ["head: 0.6"]),
    "lexicon": (("seat", "restArms"), ["seat(p, C.B, o, C.px); " + REST, "p.headX = (p.headX || 0) + 0.12;"], []),
    "ignition": (("stand",), ["stand(p);", "p.shLX = 0.62; p.shRX = 0.62; p.shLY = -0.12; p.shRY = 0.12; p.shLZ = -0.14; p.shRZ = 0.14;", "p.elL = 0.35; p.elR = 0.35;",
                              "o.follow = true;"], []),
    "lung": (("recline", "restArms"), ["recline(p, C.B, o, C.px, 0.45, 0.25, 0.9); restArms(p, 0.25, 0.1, 1.1);"], ["head: 0.5", "recline: 0.45"]),
    "orrery": (("recline",), ["recline(p, C.B, o, C.px, 0.45, 0.15, 0.6);", "p.shLX = 0.12; p.shRX = 0.12; p.shLY = 0; p.shRY = 0; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 0.15; p.elR = 0.15;"],
               ["head: 0.7", "recline: 0.45"]),
    "spinneret": (("stand",), ["stand(p);", "p.shLX = 0.12; p.shRX = 0.12; p.shLY = 0; p.shRY = 0; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.2; p.elR = 0.2;", "o.follow = true;"], []),
    "thorn": (("recline", "restArms"), ["recline(p, C.B, o, C.px, 0.42, 0.2, 0.75); restArms(p, 0.2, 0.2, 0.9);"], ["head: 0.8", "recline: 0.42"]),
    "bellows": (("lieBack",), ["lieBack(p, o);", "p.hipLX = 0.25; p.hipRX = 0.25; p.knL = -0.45; p.knR = -0.45; p.shLZ = -0.12; p.shRZ = 0.12;"], ["head: 0.6", "lying: true"]),
    "bloom": (("lieBack",), ["lieBack(p, o);", "p.shLZ = -0.15; p.shRZ = 0.15;"], ["head: 0.6", "lying: true"]),
    "orchard": (("recline", "restArms"), ["recline(p, C.B, o, C.px, 0.52, 0.2, 0.7); restArms(p, 0.35, 0.12, 1.05);"], ["head: 0.9", "recline: 0.52"]),
    "inmost": (("recline",), ["recline(p, C.B, o, C.px, 0.26, 0.1, 0.35);", "p.shLX = 0.05; p.shRX = 0.05; p.shLY = 0; p.shRY = 0; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.15; p.elR = 0.15;"],
               ["head: 0.5", "recline: 0.26"]),
    "lattice": (("seat", "restArms"), ["seat(p, C.B, o, C.px); " + REST, "o.look = false;"], ["head: 0.6"]),
    "murmur": (("seat", "restArms"), ["seat(p, C.B, o, C.px); " + REST, "p.headX = (p.headX || 0) + 0.1;"], ["head: 0.6"]),
    "galvanic": (("seat",), ["seat(p, C.B, o, C.px);", "p.shLX = 0.8; p.shRX = 0.8; p.shLY = 0; p.shRY = 0; p.shLZ = -0.06; p.shRZ = 0.06; p.elL = 0.85; p.elR = 0.85;"], []),
    "stepmill": (("walkLegs",), ["walkLegs(p, C.m, 0.3, 0.75);", "p.hipLX += 0.3; p.hipRX += 0.3;",
                                 "p.shLX = 0.95; p.shRX = 0.95; p.shLY = 0; p.shRY = 0; p.shLZ = -0.1; p.shRZ = 0.1; p.elL = 0.85; p.elR = 0.85;", "o.follow = true;"], ["speed: 0.45"]),
    "galley": (("seat",), ["seat(p, C.B, o, C.px);", "p.shLX = 1.0; p.shRX = 1.0; p.shLY = 0; p.shRY = 0; p.shLZ = -0.12; p.shRZ = 0.12; p.elL = 0.9; p.elR = 0.9;"], []),
    "yoke": (("stand",), ["stand(p);", "p.shLX = 1.7; p.shRX = 1.7; p.shLY = 0; p.shRY = 0; p.shLZ = -0.22; p.shRZ = 0.22; p.elL = 2.0; p.elR = 2.0;", "o.follow = true;"], []),
    "palate": (("recline",), ["recline(p, C.B, o, C.px, 0.35, 0.2, 0.75);", "p.shLX = 0.42; p.shRX = 0.42; p.shLY = 0; p.shRY = 0; p.shLZ = -0.08; p.shRZ = 0.08; p.elL = 0.95; p.elR = 0.95;",
                              "p.headX = (p.headX || 0) - 0.2;"], ["head: 0.8", "recline: 0.35"]),
    "somnarium": (("lieBack",), ["lieBack(p, o);"], ["head: 0.5", "lying: true"]),
    "mindseye": (("recline", "restArms"), ["recline(p, C.B, o, C.px, 0.52, 0.2, 0.75); restArms(p, 0.35, 0.1, 1.1);"], ["head: 0.5", "recline: 0.52"]),
    "mirrorhands": (("seat",), ["seat(p, C.B, o, C.px);", "p.shLX = 1.0; p.shRX = 1.0; p.shLY = 0; p.shRY = 0; p.shLZ = -0.07; p.shRZ = 0.07; p.elL = 0.5; p.elR = 0.5;",
                                "p.headX = (p.headX || 0) + 0.25;"], []),
    "throatway": (("floorSit",), ["floorSit(p, C.B, o, C.px);", "p.spineX = 0; p.chestX = 0;", "o.look = false;"], ["head: 0.7"]),
    "vigil": (("stand", "arms"), ["stand(p); arms(p, 0.06, 0.08);", "o.look = false; o.follow = true;"], ["head: 0.5"]),
    "ganglion": (("seat",), ["seat(p, C.B, o, C.px);", "p.shLX = 0.2; p.shRX = 0.2; p.shLY = 0; p.shRY = 0; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.45; p.elR = 0.45;", "o.look = false;"], ["head: 0.5"]),
}
ARBOUR = [("arbour", ("lieBack",), ["lieBack(p, o);"], ["head: 0.6", "lying: true"]),
          ("healer", ("stand",), ["stand(p);", "p.shLX = 0.95; p.shRX = 0.95; p.shLY = -0.18; p.shRY = 0.18; p.shLZ = -0.05; p.shRZ = 0.05;",
                                  "p.elL = 1.15; p.elR = 1.15; p.headX = (p.headX || 0) + 0.45; o.follow = true;"], [])]


def pose_js(k):
    d = KIND[k]
    sets = ARBOUR if k == "arbour" else [(k,) + POSE[k]]
    helpers = []
    for _, h, _, _ in sets:
        helpers += [x for x in h if x not in helpers]
    if len(sets) > 1:
        what = "; ".join("`%s`, %s" % (n, S.POSE_NOTE[n]) for n, _, _, _ in sets)
    else:
        what = S.POSE_NOTE[k]
    text = ("How she is held at the %s (WP-%s, CLIENT 5.3): %s. A placeholder: the posture alone, until the package poses "
            "her in the kind's modes. A pose module imports nothing but ./poses.js." % (name(k), d["wp"], what))
    out = [jscomment(text), "import { registerPose, %s } from './poses.js';" % ", ".join(helpers), ""]
    for i, (n, _, body, extra) in enumerate(sets):
        if i:
            out.append("")
        out.append("registerPose('%s', {" % n)
        if extra:
            out.append("  %s," % ", ".join(extra))
        out.append("  pose(p, o%s) {" % (", C" if any("C." in b for b in body) else ""))
        out += ["    " + b for b in body]
        out.append("  },")
        out.append("});")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------------------------------------------- docs/hollow-kinds/<key>.md
def para(text):
    return "\n".join(textwrap.wrap(text, W, break_long_words=False, break_on_hyphens=False))


def bullets(text):
    return "\n".join(textwrap.wrap(text, W, initial_indent="* ", subsequent_indent="  ", break_long_words=False, break_on_hyphens=False))


def rates(d, zero="0"):
    if not d:
        return "nothing"
    return ", ".join("%s %s" % (a, ("%g" % b)) for a, b in d.items())


GROWS = ("arbour", "bellows", "bloom", "consoler", "ganglion", "mimic", "mindseye", "mirrorhands", "murmur", "palate", "spinneret", "vigil")
REWORD = (                                   # the selection's history notes and open questions, said as they stand now
    ("recaptured women are lashed, stock falls in the halls", "recaptured women come in hurt, stock falls in the halls"),
    (" (no separate see-through lantern is built)", ""),
    ("A carried or dropped band reads where it is (a decoy); what the missing alarm makes of it is decided later",
     "A dropped band reads as its wearer where it lies: a decoy that works once"),
    ("fixed, railed catwalks and stairs instead of a moving gantry (nav-safe)", "fixed, railed catwalks and stairs, never a moving gantry"),
    ("the player's 'play a call' is removed", "the player can stop its calls but never play one"),
    ("No harness on the body (the Marionette's harness replaced by a padded forearm bar)", "No harness on the body, only a padded forearm bar for the weak"),
    ("; renamed from 'Lymph Bellows'", ""), ("; renamed so nothing suggests extraction from the bone", ""),
    ("No quickening: nothing is shown or done", "Nothing is shown or done"), ("the Systole Bank's limb cuffs are dropped; ", ""),
    ("; whether the player may speak through it is decided later (a fixed list of phrases if so)", "; the player never speaks through it"),
    ("; every pairing through target_ok", ""), (" (needs the framework's conscious_floor fix)", ""),
)


def place(text):
    text = re.sub(r"^every deck \(listed on deck \d\) - Every deck", "every deck", text)
    m = re.match(r"(\d) - (The [A-Z][\w ]+?) - (.*)$", text, re.S)
    return "deck %s (%s): %s" % (m[1], m[2].replace("The ", "the ", 1), m[3]) if m else text


def places(text):
    m = re.match(r"(\d+) - (.*)$", text, re.S)
    return text if not m else m[2] if m[1] == "0" else "%s, %s" % (m[1], m[2])


def reword(text):
    for a, b in REWORD:
        if a in text:
            USED.add(a)
        text = text.replace(a, b)
    return text


USED = set()


def docs_md(k):
    d, f = KIND[k], SEL[k]["fields"]
    draw, idle, shed, makes, eats, stores, heat, mult, tray = S.ECON[k]
    wave = d["wp"].split(".")[0]
    al = S.ALIEN[k]
    pose = S.POSES.get(k, k)
    L = ["# %s (`%s`)" % (name(k), k), ""]
    L.append(para("Status: planned, wave %s (WP-%s). Its row (`sentient/hollow/kspec/%s.py`) is a stub with `live=False`: no hive "
                  "builds one, and its modules hold only the bones every kind starts from. The package that builds the kind "
                  "replaces this page with how it works." % (wave, d["wp"], k)))
    L += ["", para('The Hollow call it %s, "%s".' % al), "", "## What it is", "", para(S.DESCRIBE[k]), "", para(reword(f["Concept"])), ""]
    L += ["## Where and how", ""]
    L.append(bullets("**Place:** " + place(f["Deck / hall"]).rstrip(".") + "."))
    if k in GROWS:
        L.append(bullets("**It may also grow** in an empty alcove of the lower decks (`ring_alcove_*`, `root_alcove_*`) when the hive "
                         "gives itself a new machine."))
    L.append(bullets("**Places and pose:** " + places(f["Slots / pose"]).rstrip(".") + "."))
    L.append(bullets("**Tended by:** " + f["Tended by"].rstrip(".") + "."))
    L += ["", "## What it never does", "", para(reword(f["Boundary rework"])), ""]
    L += ["## The row", "", "| | |", "|---|---|"]
    L.append("| block | %d `hdev_%s` \"%s\", %s, light %d |" % (d["id"], k, d["label"], d["shape"], d["light"]))
    L.append("| decks, halls | %s: %s |" % (", ".join(str(x) for x in d["deck"]), ", ".join("`%s`" % h for h in S.HALLS[k])))
    L.append("| tier | %s |" % d["tier"])
    if d["slots"]:
        L.append("| places | %d, pose %s%s |" % (d["slots"], "`%s`" % pose if isinstance(pose, str) else ", ".join("`%s`" % x for x in pose),
                                                "" if d["capacity"] else "; not counted as room for captives"))
        L.append("| release | \"%s\" |" % S.FREE[k])
    else:
        L.append("| places | none: a fixture |")
    L.append("| power | %s |" % ("draws none" if not draw and not idle else " + ".join(
        x for x in (("%g a place at work" % draw) if draw else "", ("%g idle" % idle) if idle else "") if x)
        + (", let go %s when a deck runs short" % {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "last (care)"}[shed])))
    if k == "galvanic":
        L[-1] = "| power | makes it |"
    L.append("| makes a game hour | %s |" % rates(makes))
    L.append("| uses a game hour | %s%s |" % (rates(eats), "; heat %g" % heat if heat else ""))
    if stores or tray:
        L.append("| holds | %s |" % "; ".join(x for x in ("adds room for " + rates(stores) if stores else "", "a tray of " + rates(tray) if tray else "") if x))
    wants = [x for x in ("harvest", "labor", "archive", "transport", "choir") if k in S.WANTS[x]]
    if wants:
        L.append("| wanted most by | the %s doctrine%s |" % (" and ".join(wants), "s" if len(wants) > 1 else ""))
    if ECON_NOTE[k]:
        L += ["", para("How the rates are read: %s." % ECON_NOTE[k].rstrip("."))]
    L += ["", "The tile's state (`tile.st`), each key with the least change worth a push (0: any change):", "",
          "| key | step | what it says |", "|---|---|---|"]
    for a, st in S.ST[k].items():
        L.append("| `%s` | %g | %s |" % (a, st, S.STWORDS[k][a]))
    L += ["", para("Its files: `sentient/hollow/kspec/{0}.py`, `sentient/hollow/dev_{0}.py`, `sentient/hollow/klines/{0}.py`, "
                   "`web/js/hollow/kind_{0}.js`, `web/js/hollow/pose_{0}.js`, `tests/kinds/{0}.py`. The design: plan.md WP-{1}, "
                   "controls.md {2}, client_arch.md {3}, integration.md 2.1-2.3 (docs/factory-design/design/).".format(
                       k, d["wp"], CTL_SEC[k], CLIENT_SEC[k])), ""]
    if not d["slots"]:
        L[-2] = L[-2].replace(", `web/js/hollow/pose_%s.js`" % k, "")
    return "\n".join(L)


# ------------------------------------------------------------------------------------------------- the lists
AGG = {
    "fold": ("kinds_fold.js", "// The kinds of the Fold (deck 1): the aggregator of their kind modules (plan 0.3, Appendix B; CLIENT 3.1). Each kind\n"
             "// lives in its own module, web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function\n"
             "// sound`), and this file only lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never\n"
             "// replaced). A kind's package fills its own module and leaves this file as it is.\n"),
    "works": ("kinds_works.js", None), "engine": ("kinds_engine.js", None), "every": ("kinds_every.js", None),
}


def agg_js(a, old):
    """The aggregator: its header kept but for the sentences about the missing imports; the imports and the collect call."""
    keys = [k for k in KEYS if KIND[k]["agg"] == a]
    head = []
    for ln in old.split("\n"):
        if not ln.startswith("//"):
            break
        head.append(ln)
    text = " ".join(x[2:].strip() for x in head)
    text = re.split(r"\s*Empty until WP-31", text)[0]
    text += " A kind's package fills its own module and never edits this file."
    out = [jscomment(text), "import { collect } from './kinds_common.js';"]
    out += ["import * as %s from './kind_%s.js';" % (k, k) for k in keys]
    out.append("")
    lst, cur, pre = [], "  ", "  "
    for i, k in enumerate(keys):
        p = k + ("," if i < len(keys) - 1 else "")
        if len(cur) + len(p) + 1 > W:
            lst.append(cur.rstrip())
            cur = pre + p
        else:
            cur += (" " if cur.strip() else "") + p
    lst.append(cur)
    one = "const { KIND, SOUND } = collect({ %s });" % ", ".join(keys)
    out.append(one if len(one) <= W else "const { KIND, SOUND } = collect({\n%s,\n});" % "\n".join(lst))
    out.append("export { KIND, SOUND };")
    return "\n".join(out) + "\n"


def poses_all_js():
    held = [k for k in KEYS if KIND[k]["slots"]]
    text = ("Every pose of the Hollow's holds in one import (plan 0.3): poses.js and each kind's pose module (pose_<key>.js, which "
            "imports nothing but ./poses.js and calls registerPose for its hold kinds). The hub (index.js) imports this for the "
            "browser, so person.js and the crowd find every registered pose; the Node suites import it to see them all.")
    return jscomment(text) + "\n//\n" + jscomment(
        "One line a kind that holds anyone, in the registry's order (the Tally Spindle, the Lull Censer and the Calling Carillon "
        "hold nobody). A kind's package fills its own module and never edits this file.") + "\n" + "".join(
        "import './pose_%s.js';\n" % k for k in held) + "\nexport * from './poses.js';\n"


def tuple_lines(name_, keys, indent):
    pre, cur, out = name_ + " = (", name_ + " = (", []
    for i, k in enumerate(keys):
        p = '"%s"%s' % (k, ", " if i < len(keys) - 1 else ")")
        if len(cur) + len(p.rstrip()) > W:
            out.append(cur.rstrip())
            cur = " " * len(pre) + p
        else:
            cur += p
    out.append(cur)
    return "\n".join(out)


V1 = ("berth", "frame", "cocoon", "loom", "memory", "cradle", "organ", "dynamo", "maw", "vine", "echo", "skinvat", "rest", "nexus")


def main():
    root = os.path.abspath(sys.argv[1])
    only = set(sys.argv[2:])
    n = {"new": 0, "changed": 0, "same": 0}

    def put(rel, text):
        p = os.path.join(root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        if old == text:
            n["same"] += 1
            return
        n["new" if old is None else "changed"] += 1
        with open(p, "w", encoding="utf-8") as f:
            f.write(text)
        for i, ln in enumerate(text.split("\n"), 1):
            if len(ln) > W and not rel.endswith(".md"):
                print("LONG %s:%d %d" % (rel, i, len(ln)))

    def want(x):
        return not only or x in only
    for k in KEYS:
        if want("rows"):
            put("sentient/hollow/kspec/%s.py" % k, row_py(k))
        if want("dev"):
            put("sentient/hollow/dev_%s.py" % k, dev_py(k))
        if want("klines"):
            put("sentient/hollow/klines/%s.py" % k, klines_py(k))
        if want("tests"):
            put("tests/kinds/%s.py" % k, tests_py(k))
        if want("js"):
            put("web/js/hollow/kind_%s.js" % k, kind_js(k))
        if want("poses") and KIND[k]["slots"]:
            put("web/js/hollow/pose_%s.js" % k, pose_js(k))
        if want("docs"):
            put("docs/hollow-kinds/%s.md" % k, docs_md(k))
    if want("lists"):
        for a, (fn, _) in AGG.items():
            p = os.path.join(root, "web/js/hollow", fn)
            old = open(p, encoding="utf-8").read()
            if "Empty until WP-31" in old:
                put("web/js/hollow/" + fn, agg_js(a, old))
        put("web/js/hollow/poses_all.js", poses_all_js())
        p = os.path.join(root, "sentient/hollow/kspec/__init__.py")
        old = open(p, encoding="utf-8").read()
        put("sentient/hollow/kspec/__init__.py", re.sub(r"KINDS = \(.*?\)\n", lambda m: tuple_lines("KINDS", V1 + tuple(KEYS), 9) + "\n", old, count=1, flags=re.S))
        p = os.path.join(root, "sentient/hollow/klines/__init__.py")
        old = open(p, encoding="utf-8").read()
        put("sentient/hollow/klines/__init__.py", re.sub(r"\nKINDS = \(.*?\)\n", lambda m: "\n" + tuple_lines("KINDS", tuple(KEYS), 9) + "\n", old, count=1, flags=re.S))
    print(n)
    if want("docs"):
        for a, _ in REWORD:
            if a not in USED:
                print("REWORD never used:", a)


if __name__ == "__main__":
    main()
