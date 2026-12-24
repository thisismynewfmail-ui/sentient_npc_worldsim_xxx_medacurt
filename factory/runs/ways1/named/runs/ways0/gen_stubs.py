"""Writes the Works' nine stub kinds into a worktree (package WAYS0): WP-31's templates (runs/wp31s/gen_stubs.py) on
stub_data.py of this folder.  A rerun writes the same bytes.

    python3 -B gen_stubs.py <worktree> [rows|dev|klines|tests|js|pose|docs|yard ...]      (nothing named: everything)"""
import os
import re
import sys
import textwrap

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import stub_data as S                       # noqa: E402

W = 120
ORDINAL = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "last (care)"}


def of(name):
    """'the Shunt's', 'the Ossuary Stacks\''."""
    return name + ("'" if name.endswith("s") else "'s")


def low(s):
    return " ".join(w[:1].lower() + w[1:] for w in s.split(" "))


def pystr(text, indent, first, last=","):
    assert '"' not in text, text
    lines, room, cur = [], W - indent - 2 - len(last), ""
    for w in text.split(" "):
        if len(cur) + len(w) + 1 > room and cur:
            lines.append(cur + " ")
            cur = w
        else:
            cur = (cur + " " + w) if cur else w
    lines.append(cur)
    return "\n".join('%s"%s"%s' % (first if i == 0 else " " * indent, ln, last if i == len(lines) - 1 else "") for i, ln in enumerate(lines))


def num(v):
    return repr(v) if isinstance(v, bool) or isinstance(v, int) else repr(float(v))


def pydict(d):
    return "{%s}" % ", ".join('"%s": %s' % (a, num(b)) for a, b in d.items())


def pytup(t):
    return "()" if not t else "(%s%s)" % (", ".join('"%s"' % x if isinstance(x, str) else str(x) for x in t), "," if len(t) == 1 else "")


def laid(pre, pieces, end):
    """`pre` and the pieces on lines of at most W columns, the next lines under the first piece."""
    out, cur = [], pre
    for i, p in enumerate(pieces):
        p += end if i == len(pieces) - 1 else ", "
        if len(cur) + len(p.rstrip()) > W:
            out.append(cur.rstrip())
            cur = " " * len(pre) + p
        else:
            cur += p
    return "\n".join(out + [cur])


def fields(items, indent=4):
    return laid(" " * indent, items, ",")


def doc(text):
    """A module docstring in the repository's way: 120 columns, two spaces after a sentence inside it."""
    text = re.sub(r"([a-z0-9)])\. ([A-Z])", r"\1.  \2", text)
    return '"""%s"""' % "\n".join(textwrap.wrap(text, W - 3, break_long_words=False, break_on_hyphens=False))


def row_py(k):
    d, (idle, power, shed, makes, eats, mult, tray) = S.KIND[k], S.ECON[k]
    holds = d["slots"] > 0
    L = [doc("KindSpec row: the %s, a stub until its package d7-%s (sentient/hollow/kindspec.py; what it is, where it stands and what "
             "it makes and uses from the design of the factory's transport, sections %s). Plain data." % (d["name"], k, S.DESIGN[k])), "",
         "ROW = dict(",
         fields(['key="%s"' % k, 'name="%s"' % d["name"], 'label="%s"' % d["name"], 'noun="the %s"' % low(d["name"])]),
         pystr(d["describe"], 13, "    describe="),
         fields(['alien=("%s", "%s")' % d["alien"], "gen=(2,)", 'tier="B"', 'module="dev_%s"' % k, "hooks=()"])]
    one = "    deck=%s, hall=%s," % (pytup(d["deck"]), pytup(d["hall"]))
    L += [one] if len(one) <= W else ["    deck=%s," % pytup(d["deck"]), laid("    hall=(", ['"%s"' % h for h in d["hall"]], "),")]
    L.append('    block={"id": %d, "label": "%s", "shape": "%s", "rgb": %s, "light": %d},'
             % (S.FIRST + S.KEYS.index(k), d["name"], d["shape"], d["rgb"], d["light"]))
    it = ["slots=%d" % d["slots"], "holds=%s" % holds, "capacity=False", "pose=%s" % ('"%s"' % k if holds else None), "crowned=False", "care=False"]
    L.append(fields(it + (['free_label="%s"' % S.FREE[k]] if holds else [])))
    L.append("    draw=0.0, idle=%s, needs_power=%s, shed=%s," % (num(idle), power, shed))
    L += ["    # " + ln for ln in textwrap.wrap(S.ECON_NOTE[k], W - 6)]
    L.append("    makes=%s, eats=%s, stores={}, heat=0.0," % (pydict(makes), pydict(eats)))
    L.append("    mult=%s, tray=%s," % (pytup(mult), pydict(tray)))
    L.append(laid("    st={", ['"%s": %s' % (a, num(st)) for a, (st, _) in S.ST[k].items()], "},"))
    if holds:
        L += ['    session={"kind": "transit"},', '    body={"posture": "standing"},']
    L += ['    doctrine={"wants": {}, "gate": None},', "    live=False, distressing=%s," % holds, ")"]
    return "\n".join(L) + "\n"


def dev_py(k):
    d = S.KIND[k]
    return '''%s
from .dev_basic import from_spec
from .devices import Kind, register


@register
@from_spec
class %s(Kind):
    kind = "%s"
''' % (doc("The %s (docs/hollow-kinds/%s.md; package d7-%s): a stub. Its row, kspec/%s.py, is not live, so no hive builds one; this module "
           "only registers the bones every kind starts from, so that the devices and the registry name the same kinds. The package "
           "writes the kind here and sets its row live." % (d["name"], k, k, k)), k.capitalize(), k)


def klines_py(k):
    return '''%s

LINES = {}
THOUGHTS = {}
PERSONA = None
WORDS = {}
PAINS = None
DONE = {}
LOG = {}
''' % doc("The %s's words (sentient/hollow/klines/__init__.py has the format): what she says and thinks on the ride, and the panel's "
          "answers. A stub: empty until its package d7-%s writes them." % (S.KIND[k]["name"], k))


def tests_py(k):
    return '''%s


def checks(ctx):
    return []
''' % doc("What is the %s alone (docs/hollow-kinds/%s.md, package d7-%s; tests/test_hollow_kind.py runs it after its own checks of every "
          "kind). A stub: nothing yet." % (of(S.KIND[k]["name"]), k, k))


def jscomment(text):
    return "\n".join("// " + ln for ln in textwrap.wrap(text, W - 3, break_long_words=False, break_on_hyphens=False))


def kind_js(k):
    d = S.KIND[k]
    return "%s\nimport { stubKind } from './kinds_common.js';\n\nexport default stubKind('%s', { shape: '%s', deck: %s, tier: '%s', slots: %d, pose: %s });\n" % (
        jscomment("The %s (docs/hollow-kinds/%s.md; package d7-%s): stubKind's placeholder over its anchor until the package draws it. No "
                  "hive builds one while its row is not live." % (d["name"], k, k)),
        k, d["shape"], "null" if len(d["deck"]) > 1 else d["deck"][0], d["cls"], d["slots"], "'%s'" % k if d["slots"] else "null")


def pose_js():
    return jscomment("How she stands in a Litter (package d7-litter): upright on the footboard, her back to the brace, a hand round the side rib "
                     "at either hip. A placeholder: the posture alone, until the package poses her for the ride - the step up, the start, a "
                     "bend, a halt. A pose module imports nothing but ./poses.js.") + """
import { registerPose, stand } from './poses.js';

registerPose('litter', {
  pose(p, o) {
    stand(p);
    p.shLX = 0.3; p.shRX = 0.3; p.shLY = 0; p.shRY = 0; p.shLZ = -0.3; p.shRZ = 0.3; p.elL = 0.75; p.elR = 0.75;
    o.follow = true;
  },
});
"""


def yard_js():
    out = [jscomment("The kinds of the Works (the transport of the factory: the eight machines that work the ways, most of them in the "
                     "Marshalling Yard, and the Litters): the aggregator of their kind modules (CLIENT 3.1). Each kind lives in its own module, "
                     "web/js/hollow/kind_<key>.js (`export default` its KIND v2 entry, optionally `export function sound`), and this file only "
                     "lists them; devices.js merges KIND and SOUND into its own tables (a v1 kind is never replaced). A kind's package fills its "
                     "own module and never edits this file."), "import { collect } from './kinds_common.js';"]
    out += ["import * as %s from './kind_%s.js';" % (k, k) for k in S.KEYS]
    out += ["", "const { KIND, SOUND } = collect({ %s });" % ", ".join(S.KEYS), "export { KIND, SOUND };"]
    return "\n".join(out) + "\n"


def para(text):
    return "\n".join(textwrap.wrap(text, W, break_long_words=False, break_on_hyphens=False))


def bullet(text):
    return "\n".join(textwrap.wrap(text, W, initial_indent="* ", subsequent_indent="  ", break_long_words=False, break_on_hyphens=False))


def rates(d):
    return ", ".join("%s %g" % x for x in d.items()) or "nothing"


def docs_md(k):
    d, (idle, power, shed, makes, eats, mult, tray) = S.KIND[k], S.ECON[k]
    n = d["name"]
    L = ["# %s (`%s`)" % (n, k), "",
         para("Status: planned, wave D7 (package d7-%s). Its row (`sentient/hollow/kspec/%s.py`) is a stub with `live=False`: no hive builds "
              "one, and its modules hold only the bones every kind starts from. The package that builds the kind replaces this page with "
              "how it works." % (k, k)), "",
         para('The Hollow call it %s, "%s".' % d["alien"]), "", "## What it is", "", para(d["describe"]), "", para(S.CONCEPT[k]), "",
         "## Where and how", "", bullet("**Place:** " + S.PLACE[k])]
    if k in S.GROWS:
        L.append(bullet("**It may also grow:** a hive that needs what it does builds itself one more in a slot left for it."))
    L.append(bullet("**Places and pose:** " + S.PLACES_NOTE.get(k, "none (a fixture; it holds nobody).")))
    L += [bullet("**Tended by:** " + S.TENDED[k]), "", "## What it never does", "", para(S.NEVER[k]), "", "## The row", "", "| | |", "|---|---|"]
    L.append("| block | %d `hdev_%s` \"%s\", %s, light %d |" % (S.FIRST + S.KEYS.index(k), k, n, d["shape"], d["light"]))
    L.append("| decks, halls | %s: %s |" % (", ".join(str(x) for x in d["deck"]), ", ".join("`%s`" % h for h in d["hall"])))
    L.append("| tier | B |")
    if d["slots"]:
        L += ["| places | %d, pose `%s`; not counted as room for captives |" % (d["slots"], k), "| release | \"%s\" |" % S.FREE[k],
              "| session | `transit` |"]
    else:
        L.append("| places | none: a fixture |")
    L.append("| power | %s |" % ("draws none" if not idle else "%g idle, let go %s when a deck runs short%s" % (
        idle, ORDINAL[shed], "" if power else "; it works without")))
    L += ["| makes a game hour | %s |" % rates(makes), "| uses a game hour | %s |" % rates(eats)]
    if tray:
        L.append("| holds | a tray of %s |" % rates(tray))
    if mult:
        L.append("| its rate moves with | %s |" % ", ".join(mult))
    L += ["", para("How the rates are read: %s." % S.ECON_NOTE[k]), "",
          "The tile's state (`tile.st`), each key with the least change worth a push (0: any change):", "", "| key | step | what it says |", "|---|---|---|"]
    L += ["| `%s` | %g | %s |" % (a, st, what) for a, (st, what) in S.ST[k].items()]
    files = ["sentient/hollow/kspec/%s.py", "sentient/hollow/dev_%s.py"] + (["sentient/hollow/klines/%s.py"] if d["slots"] else []) + \
            ["web/js/hollow/kind_%s.js"] + (["web/js/hollow/pose_%s.js"] if d["slots"] else []) + ["tests/kinds/%s.py"]
    L += ["", para("Its files: %s. The design: the transport of the factory (transport.md), sections %s." % (
        ", ".join("`%s`" % (f % k) for f in files), S.DESIGN[k])), ""]
    return "\n".join(L)


def main():
    root, only, n = os.path.abspath(sys.argv[1]), set(sys.argv[2:]), {"new": 0, "changed": 0, "same": 0}

    def put(what, rel, text):
        if only and what not in only:
            return
        p = os.path.join(root, rel)
        old = open(p, encoding="utf-8").read() if os.path.exists(p) else None
        n["same" if old == text else "new" if old is None else "changed"] += 1
        if old != text:
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)
        for i, ln in enumerate(text.split("\n"), 1):
            if len(ln) > W and not rel.endswith(".md"):
                print("LONG %s:%d %d" % (rel, i, len(ln)))
    for k in S.KEYS:
        put("rows", "sentient/hollow/kspec/%s.py" % k, row_py(k))
        put("dev", "sentient/hollow/dev_%s.py" % k, dev_py(k))
        put("tests", "tests/kinds/%s.py" % k, tests_py(k))
        put("js", "web/js/hollow/kind_%s.js" % k, kind_js(k))
        put("docs", "docs/hollow-kinds/%s.md" % k, docs_md(k))
        if S.KIND[k]["slots"]:
            put("klines", "sentient/hollow/klines/%s.py" % k, klines_py(k))
            put("pose", "web/js/hollow/pose_%s.js" % k, pose_js())
    put("yard", "web/js/hollow/kinds_yard.js", yard_js())
    print(n)


if __name__ == "__main__":
    main()
