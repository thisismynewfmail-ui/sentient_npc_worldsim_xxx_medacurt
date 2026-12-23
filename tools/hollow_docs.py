"""Write the tables of docs/hollow.md that name every device kind from the registry (sentient/hollow/kindspec.py) and the
factory's plan (sentient/hollow/hive2/table.py), to a path outside the repository.

    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_docs.py --out <directory>
        <directory>/hollow.md         docs/hollow.md with its tables written anew: copy it over the page
        <directory>/hollow_tables.md  the tables alone
    PYTHONDONTWRITEBYTECODE=1 python3 -B tools/hollow_docs.py --check
        nothing written: exit 1, and the names of the tables of docs/hollow.md that say something else than the registry

The tables, each between its two marks in the page (<!-- tools/hollow_docs.py: kinds --> ... <!-- /kinds -->):

    kinds    every kind: its page, its block, where it stands, how many it holds, how many of it a hive has, live or planned
    poses    every pose a held body takes (hold.k) but the first hives' own, which the page describes by hand
    state    every kind's tile state (tile.st) and each key's step
    economy  what a kind draws, makes, uses and keeps, and what moves its rate, as a factory hive reads it
    chores   what the hive's people do at it, and when

A table is changed by changing a row (sentient/hollow/kspec/<key>.py) and pasting this tool's page; the text around the
tables is written by hand.  A path inside the repository, or inside any other git working tree, is refused (exit 2):
tool output never goes into one.  tests/test_hollow_registry.py holds the page to the registry (R-9): every kind has its
row, every pose is there, the marks and the columns are this tool's; the numbers are --check's.
"""
import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

PAGE = os.path.join(ROOT, "docs", "hollow.md")
NAMES = ("kinds", "poses", "state", "economy", "chores")
FIRST14 = 14                            # the kinds of the first hives stand first in the registry (kspec/__init__.py)


# ---------------------------------------------------------------------------------------------------- where it may write
def inside(path, root):
    """Is `path` (or would it be, once written) inside `root`?  Both resolved through symlinks."""
    p = os.path.realpath(os.path.abspath(path))
    r = os.path.realpath(os.path.abspath(root))
    try:
        return os.path.commonpath([p, r]) == r
    except ValueError:                  # (different drives)
        return False


def repository_of(path):
    """The git working tree `path` is (or would be, once written) inside: this repository, or the nearest directory
    above the path that holds a .git (a checkout, a worktree, a clone) - else None."""
    if inside(path, ROOT):
        return os.path.realpath(ROOT)
    d = os.path.realpath(os.path.abspath(path))
    while True:
        if os.path.exists(os.path.join(d, ".git")):
            return d
        up = os.path.dirname(d)
        if up == d:
            return None
        d = up


# ---------------------------------------------------------------------------------------------------- the tables
def grid(head, rows):
    """A Markdown table; a bar inside a cell is escaped, an empty cell is a dash."""
    def line(cells):
        return "| %s |" % " | ".join(str(c).replace("|", "\\|") if c not in ("", None) else "-" for c in cells)
    return "\n".join([line(head), "|%s|" % "|".join("---" for _ in head)] + [line(r) for r in rows])


def amounts(d):
    """{"plates": 0.35, "silk": 0.45} -> "plates 0.35, silk 0.45"; a thing at no rate of its own has no number."""
    return ", ".join(k + (" %g" % v if v else "") for k, v in d.items() if not k.startswith("_"))


def kind_link(k):
    """A kind's key, as a link to its page when it has one."""
    page = "hollow-kinds/%s.md" % k
    return "[`%s`](%s)" % (k, page) if os.path.isfile(os.path.join(ROOT, "docs", *page.split("/"))) else "`%s`" % k


def built(k):
    """How many a hive builds, small / medium / large: a range where its doctrine decides.  Berths and rest niches fill
    what room their halls have; a kind of the Works the plan has no place for yet has none ("")."""
    from sentient.hollow import kindspec as KS
    from sentient.hollow.hive2 import table as T
    if k not in T.BASE:
        return "" if k in KS.WORKS_KEYS else "by room"
    out = []
    for size in T.SIZES:
        n = sorted({T.count(k, size, d) for d in T.DOCTRINES})
        out.append("%d" % n[0] if len(n) == 1 else "%d-%d" % (n[0], n[-1]))
    return " / ".join(out)


def places(r):
    if not r["holds"]:
        return "none"
    notes = (("crowned", r["crowned"]), ("care", r["care"]), ("passing", not r["capacity"] and not r["care"]))
    said = ", ".join(w for w, on in notes if on)
    return "%d%s" % (r["slots"], " (%s)" % said if said else "")


def kinds(KS):
    rows = []
    for k, r in KS.SPECS.items():
        rows.append((kind_link(k), r["name"], r["alien"][0] if r["alien"] else "",
                     "%d %s" % (r["block"]["id"], r["block"]["shape"]),
                     "%s: %s" % (", ".join(str(d) for d in r["deck"]), ", ".join("`%s`" % h for h in r["hall"])),
                     places(r), built(k), ", ".join(d for d, w in r["doctrine"]["wants"].items() if w > 1),
                     "build it" if r["live"] else "planned"))
    return grid(("kind", "machine", "the Hollow's word", "block", "deck: halls", "places", "in a hive (S / M / L)",
                 "wanted most by", "hives"), rows)


def poses(KS):
    rows = []
    for k, r in list(KS.SPECS.items())[FIRST14:]:
        if not r["holds"]:
            continue
        if isinstance(r["pose"], str):
            rows.append(("`%s`" % r["pose"], kind_link(k), "each of %d" % r["slots"] if r["slots"] > 1 else "the one",
                         r["body"]["posture"]))
        else:                           # (a pose a place: the row's posture is the first one's, what the kind is for)
            rows += [("`%s`" % p, kind_link(k), "the %s of %d" % (("first", "second", "third", "fourth")[i], r["slots"]),
                      r["body"]["posture"] if i == 0 else "its own (the page)") for i, p in enumerate(r["pose"])]
    return grid(("k", "kind", "its place", "the body"), rows)


def state(KS):
    rows = [(kind_link(k), ", ".join("`%s` %g" % (a, s) for a, s in r["st"].items())) for k, r in KS.SPECS.items()]
    return grid(("kind", "its keys, each with the least change worth a push (0: any)"), rows)


def economy(KS):
    rows = []
    for k in KS.SPECS:
        f = {n: KS.field(k, n, 2) for n in ("draw", "idle", "shed", "makes", "eats", "stores", "tray", "heat", "mult")}
        power = " + ".join(w % x for w, x in (("%g", f["draw"]), ("%g idle", f["idle"])) if x)
        keeps = "; ".join(x for x in (amounts(f["stores"]) and "room for " + amounts(f["stores"]),
                                      amounts(f["tray"]) and "a tray of " + amounts(f["tray"])) if x)
        rows.append((kind_link(k), power, f["shed"], "%g" % f["heat"] if f["heat"] else "", amounts(f["makes"]),
                     amounts(f["eats"]), keeps, ", ".join(f["mult"])))
    return grid(("kind", "power", "let go", "heat", "makes", "uses", "keeps", "its rate moves with"), rows)


def rule(r):
    """A DSL rule as the code would say it: [["dev.st.tray", ">", 0]] -> "dev.st.tray > 0"."""
    out = []
    for c in r or ():
        if isinstance(c, dict):
            out.append("(%s)" % " or ".join(rule(x) for x in c["any"]))
        elif c[1] == "is":
            out.append(c[0] if c[2] else "not " + c[0])
        else:
            out.append("%s %s %s" % (c[0], c[1], c[2] if not isinstance(c[2], str) else "'%s'" % c[2]))
    return " and ".join(out) or "always"


def chores(KS):
    rows = []
    for k in KS.SPECS:
        # (a first hives' kind has some of its chores in a factory hive alone: its v2 fields)
        both = {c["job"] for c in KS.SPECS[k]["chores"]} if 1 in KS.SPECS[k]["gen"] else None
        for c in KS.field(k, "chores", 2):
            rows.append((kind_link(k), "`%s`%s" % (c["job"], "" if both is None or c["job"] in both else " (factory)"),
                         " or ".join(c["caste"]), "%g s" % c["dur"], "`%s`" % rule(c["when"]), amounts(c["needs"]),
                         "%g h" % c["unseen_h"] if c["unseen_h"] else "never"))
    return grid(("kind", "job", "who", "takes", "opens when", "with", "unseen, done after"), rows)


def tables():
    """{name: the table's text}, in NAMES' order."""
    from sentient.hollow import kindspec as KS
    return {n: globals()[n](KS) for n in NAMES}


# ---------------------------------------------------------------------------------------------------- the page
def marks(name):
    return "<!-- tools/hollow_docs.py: %s -->" % name, "<!-- /%s -->" % name


def found(page):
    """{name: the table between its marks} of a page.  ValueError if a table's marks are not there exactly once."""
    out = {}
    for n in NAMES:
        a, b = marks(n)
        if page.count(a) != 1 or page.count(b) != 1 or page.index(a) > page.index(b):
            raise ValueError("the marks of the table '%s' (%s ... %s) are not in the page once" % (n, a, b))
        out[n] = page[page.index(a) + len(a):page.index(b)].strip("\n")
    return out


def written(page, tabs):
    """The page with each table between its marks written anew."""
    found(page)
    for n in NAMES:
        a, b = marks(n)
        i, j = page.index(a) + len(a), page.index(b)
        page = page[:i] + "\n" + tabs[n] + "\n" + page[j:]
    return page


def behind(page, tabs):
    """The tables of a page that differ from the registry's: [(name, how many lines of it)]."""
    out = []
    for n, was in found(page).items():
        a, b = was.split("\n"), tabs[n].split("\n")
        if a != b:
            out.append((n, len(set(a) ^ set(b))))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description="docs/hollow.md's tables, from the registry.")
    ap.add_argument("--out", help="a directory outside the repository: hollow.md and hollow_tables.md are written there")
    ap.add_argument("--check", action="store_true", help="write nothing; exit 1 if a table of docs/hollow.md is behind")
    a = ap.parse_args(argv)
    if bool(a.out) == a.check:
        ap.error("give --out <directory>, or --check")
    if a.out:
        repo = repository_of(a.out)
        if repo is not None:
            print("hollow_docs: refused - %s is inside a repository (%s); give a path outside it" % (a.out, repo))
            return 2
    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    tabs = tables()
    late = behind(page, tabs)
    said = ", ".join("%s (%d lines)" % x for x in late)
    if a.check:
        print("hollow_docs: docs/hollow.md " + ("is behind the registry in: %s - paste the page --out writes" % said if late
                                                else "says what the registry says (%d tables)" % len(tabs)))
        return 1 if late else 0
    os.makedirs(a.out, exist_ok=True)
    alone = "\n\n".join("%s\n%s\n%s" % (marks(n)[0], tabs[n], marks(n)[1]) for n in NAMES) + "\n"
    for name, text in (("hollow.md", written(page, tabs)), ("hollow_tables.md", alone)):
        path = os.path.join(a.out, name)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    print("hollow_docs: %d tables -> %s (%s)" % (len(tabs), os.path.join(a.out, "hollow.md"),
                                                 "changed: %s" % said if late else "nothing changed"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
