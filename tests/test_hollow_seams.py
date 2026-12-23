"""The seams between the Hollow's packages (INTEG): what one package hands another, and no package's own suite sees.

    python tests/test_hollow_seams.py                the lot
    python tests/test_hollow_seams.py names known    only these sections

 names   read from the sources, so that a line no test runs is checked like any other: every name the Hollow, its suites
         and its tools take from another of the project's modules is there, the arguments of every call between them fit,
         and every name a browser module imports is exported by the module it names
 stand   the stand-in hive of the suites (hollowstand.v2_hive) is the hive the game's own HollowManager records from the
         same plan: the same devices with their kinds, decks, halls, places and first state, the same pens on the same
         decks (a stand-in that builds what no hive has - a stub's machine, say - spoils every number taken on it)
 known   what the hive has had from a woman (read, heard out) reaches the rules of the factory's Cantor that ask for it
         (idx.*, taken.*): one read out leaves the Memory Loom, and one already read is not sent to it again

Python is run as PYTHONDONTWRITEBYTECODE=1 python3 -B; nothing here writes into the repository.
"""
import ast
import glob
import importlib
import importlib.util
import inspect
import os
import random
import re
import sys
import time
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.path.insert(0, ROOT)
sys.dont_write_bytecode = True

import hollowstand as HS                                       # noqa: E402

FAILS = []


def check(ok, msg):
    print(("ok   " if ok else "FAIL ") + msg, flush=True)
    if not ok:
        FAILS.append(msg)
    return bool(ok)


# ====================================================================== names: what one module takes from another
OURS = ("sentient", "hollowstand", "hivetwin")
READ_PY = ("sentient/hollow/**/*.py", "tests/test_hollow*.py", "tests/hivetwin.py", "tests/hollowstand.py", "tools/hollow*.py",
           "tools/bench_hollow.py")
READ_JS = ("web/js/**/*.js", "tools/**/*.mjs")


def ours(name):
    return (name or "").split(".")[0] in OURS


class Module:
    """One source file: the names it binds to other modules of the project (or to what they hold), and what it asks of
    them.  A name the file binds to anything else too - an argument, a local of the same name - is left out: a wrong
    alarm is worth nothing.  So is a call beside a `try` that expects the TypeError: a suite that calls one wrong on
    purpose, to see it refused."""

    def __init__(self, path):
        self.rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        with open(path, encoding="utf-8") as f:
            self.tree = ast.parse(f.read())
        name = self.rel[:-3].replace("/", ".")
        self.pkg = name[:-9] if name.endswith(".__init__") else name.rpartition(".")[0]
        self.alias, self.other, self.set, self.meant, self.bad = {}, set(), set(), [], []
        self.names = self.calls = 0
        for node in ast.walk(self.tree):
            self._binds(node)

    def _say(self, node, what):
        self.bad.append("%s:%d %s" % (self.rel, node.lineno, what))

    def _bind(self, name, what):
        if name in self.alias and self.alias[name] is not what:
            self.other.add(name)
        self.alias[name] = what

    def _binds(self, node):
        if isinstance(node, ast.ImportFrom):
            full = importlib.util.resolve_name("." * node.level + (node.module or ""), self.pkg) if node.level else node.module
            if not ours(full):
                return
            for a in node.names:
                if a.name == "*":
                    continue
                try:
                    m = importlib.import_module(full)
                    what = getattr(m, a.name) if hasattr(m, a.name) else importlib.import_module(full + "." + a.name)
                except ImportError as e:
                    self._say(node, "from %s import %s: %s" % (full, a.name, e))
                    continue
                self._bind(a.asname or a.name, what)
        elif isinstance(node, ast.Import):
            for a in node.names:
                if ours(a.name):
                    m = importlib.import_module(a.name)
                    self._bind(a.asname or a.name.split(".")[0], m if a.asname else sys.modules[a.name.split(".")[0]])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            g = node.args
            self.other |= {x.arg for x in g.args + g.kwonlyargs + g.posonlyargs + [y for y in (g.vararg, g.kwarg) if y]}
            if not isinstance(node, ast.Lambda):
                self.other.add(node.name)
        elif isinstance(node, ast.ClassDef):
            self.other.add(node.name)
        elif isinstance(node, ast.ExceptHandler) and node.name:
            self.other.add(node.name)
        elif isinstance(node, ast.Try):
            if any("TypeError" in ast.dump(h.type) for h in node.handlers if h.type is not None):
                self.meant.append((node.lineno - 6, node.body[-1].end_lineno))
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            self.other.add(node.id)
        elif isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Store) and isinstance(node.value, ast.Name):
            self.set.add((node.value.id, node.attr))           # (a test that plants a name there asks for nothing)

    def what(self, e):
        """What an expression names, when it is one of the project's modules or something in one; else None."""
        if isinstance(e, ast.Name):
            return self.alias.get(e.id) if e.id not in self.other else None
        if isinstance(e, ast.Attribute):
            m = self.what(e.value)
            if isinstance(m, types.ModuleType) and ours(m.__name__):
                return getattr(m, e.attr, None)
        return None

    def ask(self):
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                m = self.what(node.value)
                if isinstance(m, types.ModuleType) and ours(m.__name__) and (node.value.id, node.attr) not in self.set:
                    self.names += 1
                    if not hasattr(m, node.attr) and not _submodule(m, node.attr):
                        self._say(node, "%s.%s is not there" % (m.__name__, node.attr))
            elif isinstance(node, ast.Call):
                f = self.what(node.func)
                if not (inspect.isfunction(f) or inspect.isclass(f)) or not ours(getattr(f, "__module__", None)):
                    continue
                if any(isinstance(a, ast.Starred) for a in node.args) or any(k.arg is None for k in node.keywords):
                    continue                                    # (its arguments are known only as it runs)
                if self.rel.startswith("tests/") and any(a <= node.lineno <= b for a, b in self.meant):
                    continue
                try:
                    sig = inspect.signature(f)
                except (TypeError, ValueError):
                    continue
                self.calls += 1
                try:
                    sig.bind(*node.args, **{k.arg: k for k in node.keywords})
                except TypeError as e:
                    self._say(node, "%s.%s%s: %s" % (f.__module__, f.__qualname__, sig, e))
        return self.bad


def _submodule(m, name):
    try:
        return hasattr(m, "__path__") and importlib.util.find_spec(m.__name__ + "." + name) is not None
    except (ImportError, ValueError):
        return False


def js_source(path):
    with open(path, encoding="utf-8") as f:
        s = re.sub(r"/\*.*?\*/", " ", f.read(), flags=re.S)
    return re.sub(r"(?m)^\s*//.*$", "", s)


def js_exports(path, src, seen=()):
    """The names a browser module exports: declarations, lists, whatever it passes on from another."""
    s, out = src[path], set()
    out |= set(re.findall(r"export\s+(?:async\s+)?(?:function\*?|class|const|let|var)\s+([A-Za-z_$][\w$]*)", s))
    for m in re.finditer(r"export\s+(?:const|let|var)\s+([^;]*;)", s):                 # (export const a = 1, b = 2;)
        out |= set(re.findall(r"(?:^|,)\s*([A-Za-z_$][\w$]*)\s*=", m.group(1)))
    for m in re.finditer(r"export\s+(?:const|let|var)\s*\{([^}]*)\}", s):
        out |= {p.split(":")[-1].split("=")[0].strip() for p in m.group(1).split(",") if p.strip()}
    for m in re.finditer(r"export\s*\{([^}]*)\}", s):
        out |= {p.split(" as ")[-1].strip() for p in m.group(1).split(",") if p.strip()}
    for m in re.finditer(r"export\s*\*\s*from\s*['\"]([^'\"]+)['\"]", s):
        t = os.path.normpath(os.path.join(os.path.dirname(path), m.group(1)))
        if t in src and t not in seen:
            out |= js_exports(t, src, seen + (path,))
    return out


def sec_names():
    print("-- names: what one module takes from another is there")
    files = sorted({p for g in READ_PY for p in glob.glob(os.path.join(ROOT, g), recursive=True)})
    bad, names, calls = [], 0, 0
    for path in files:
        m = Module(path)
        bad += m.ask()
        names += m.names
        calls += m.calls
    check(names > 1500 and calls > 1000 and not bad,
          "%d files of the Hollow, its suites and its tools: the %d names they take from the project's other modules are there, the "
          "arguments of %d calls fit (%s)" % (len(files), names, calls, bad[:8]))
    src = {os.path.normpath(p): js_source(p) for g in READ_JS for p in glob.glob(os.path.join(ROOT, g), recursive=True)}
    ex, bad, n = {}, [], 0
    for path in sorted(src):
        rel = os.path.relpath(path, ROOT)
        for m in re.finditer(r"import\s+([^'\";]*?)\s*from\s*['\"](\.[^'\"]+)['\"]", src[path]):
            t = os.path.normpath(os.path.join(os.path.dirname(path), m.group(2).split("?")[0]))
            if t not in src:
                if not os.path.exists(t):
                    bad.append("%s imports %s, which is not there" % (rel, m.group(2)))
                continue
            if t not in ex:
                ex[t] = js_exports(t, src)
            b = re.search(r"\{([^}]*)\}", m.group(1))
            for p in b.group(1).split(",") if b else ():
                p = p.split(" as ")[0].strip()
                if p:
                    n += 1
                    if p not in ex[t]:
                        bad.append("%s: %s is not exported by %s" % (rel, p, os.path.relpath(t, ROOT)))
    check(n > 400 and not bad, "%d browser modules: the %d names they import are exported where they are imported from (%s)"
          % (len(src), n, bad[:8]))


# ====================================================================== stand: the stand-in hive is the game's
def sec_stand():
    print("-- stand: the suites' stand-in hive is the hive the game records from the same plan")
    from sentient.hollow import kindspec as KS
    from sentient.hollow import manager as M
    H = HS.stand_h()
    stand = HS.v2_hive(H)
    game = type("Game", (type(H),), {k: M.HollowManager.__dict__[k] for k in ("_make_record", "_record2", "_consoles_of")})()
    hive = HS._base_record("h1", 7, stand["doctrine"], stand["size"], (0, 60, 0))
    hive["gen"] = 2
    game._make_record(hive, HS.load_plan(), 2)
    a, b = stand["devices"], hive["devices"]
    keys = ("kind", "deck", "hall", "room", "slots", "occ", "st", "cfg", "on", "f")
    odd = ["%s.%s %r / %r" % (d, k, a[d].get(k), b[d].get(k)) for d in sorted(set(a) & set(b)) for k in keys
           if a[d].get(k) != b[d].get(k)]
    check(set(a) == set(b) and len(b) > 40 and not odd,
          "the same %d devices, each with its kind, deck, hall, places and first state (only here: %s; only in the game: %s; "
          "different: %s)" % (len(b), sorted(set(a) - set(b))[:4], sorted(set(b) - set(a))[:4], odd[:4]))
    stubs = sorted(k for k in KS.SPECS if not KS.live(k))
    check(all(KS.live(d["kind"]) for d in a.values()),
          "only live kinds: the place of a machine that is not built yet stays an empty bay (%d stubs in the registry)" % len(stubs))
    return stand, hive


# ====================================================================== known: what the hive has had from her
def sec_known():
    print("-- known: the factory's Cantor knows who was read and who was heard out")
    from sentient.hollow import alloc as A
    from sentient.hollow import cantor as C
    H = HS.stand_h()
    hive = HS.v2_hive(H, kinds=())
    berth = HS.device(H, hive, "berth", deck=1, i=901)
    HS.device(H, hive, "memory", deck=1, i=902)
    loom = HS.device(H, hive, "memory", deck=1, i=903)
    index = H.s.npcs.index
    who = {}
    for i, (nid, dev, read) in enumerate((("in_berth_read", berth, True), ("in_berth_unread", berth, False),
                                          ("in_loom_read", loom, True))):
        w = HS.woman(H, nid, seed=3 + i)
        if HS.hold_out(H, hive, dev, w) is not None and dev is berth:
            berth = HS.device(H, hive, "berth", deck=1, i=910 + i)
            HS.hold_out(H, hive, berth, w)
        index[nid]["taken"]["read"] = read
        who[nid] = w
    snap = C.snapshot(H, hive, H.now())
    cands = {c["nid"]: c for c in snap["cands"]}
    check(all(isinstance(cands[n].get("idx"), dict) and bool(cands[n]["idx"].get("read")) == bool(index[n]["taken"]["read"]) for n in who),
          "the plan's candidate carries what the index knows of her (%s)"
          % {n: (cands[n].get("idx") or {}).get("read") for n in who})
    went = {}
    for i in range(200):
        for _p, nid, to, why in A.exits(snap, rng=random.Random(i)):
            went.setdefault(nid, []).append((why, tuple(to)[:1]))
    loomed = [w for w in went.get("in_berth_read", ()) if w[1] == ("memory",)]
    check(len(went.get("in_loom_read", ())) == 200 and {w[0] for w in went["in_loom_read"]} == {"read"},
          "read out, she leaves the Memory Loom at the next decision (%d of 200, %s)"
          % (len(went.get("in_loom_read", ())), sorted({w[0] for w in went.get("in_loom_read", ())})))
    check(not loomed and any(w[1] == ("memory",) for w in went.get("in_berth_unread", ())),
          "a woman already read is never called from her berth to the Memory Loom again (%d of %d calls); one who was not is (%d of %d)"
          % (len(loomed), len(went.get("in_berth_read", ())),
             sum(w[1] == ("memory",) for w in went.get("in_berth_unread", ())), len(went.get("in_berth_unread", ()))))
    # in the world her own record may know it before the index does (the loom writes it there as it ends)
    w = who["in_berth_unread"]
    HS.hold_in(H, hive, H.devices.get(index["in_berth_unread"]["taken"]["dev"])[1], w,
               index["in_berth_unread"]["taken"].get("slot") or 0)
    w.d.setdefault("taken", {})["read"] = True
    c = {c["nid"]: c for c in C.snapshot(H, hive, H.now())["cands"]}["in_berth_unread"]
    check(isinstance(c.get("taken"), dict) and c["taken"].get("read") is True and all(cands[n].get("taken") is None for n in who),
          "in the world her own record is read too (taken.*), out of it there is none to read (%s)" % (c.get("taken"),))


# ====================================================================== the run
SECTIONS = {"names": sec_names, "stand": sec_stand, "known": sec_known}


def main():
    t0, c0, pace = time.time(), time.process_time(), HS.Pace(4)
    asked = [a for a in sys.argv[1:] if not a.startswith("-")]
    odd = [a for a in asked if a not in SECTIONS]
    if odd:
        print("no such section: %s (there are %s)" % (", ".join(odd), ", ".join(SECTIONS)))
        return 2
    for name in asked or SECTIONS:
        try:
            SECTIONS[name]()
        except Exception as e:
            import traceback
            traceback.print_exc()
            check(False, "%s: the checks ran to the end (%s: %s)" % (name, type(e).__name__, e))
        pace.tick(2)
    print("%d failed; %.1f s of the processor, %.1f s by the clock on the wall (this machine %.2f times as slow as a quiet one)"
          % (len(FAILS), time.process_time() - c0, time.time() - t0, pace.slow()))
    for m in FAILS:
        print("  FAILED: " + m[:200])
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
