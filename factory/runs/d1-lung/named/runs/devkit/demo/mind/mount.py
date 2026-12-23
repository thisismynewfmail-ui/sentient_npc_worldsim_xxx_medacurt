"""One kind's files laid over a tree without writing into it: the row, the module and the text module of a draft folder (the
same relative paths as the tree) are found before the tree's own by the REAL imports, so kindspec._load, captive_mind.load_minds
and the three klines loaders run on them at import exactly as they will when the files are in the tree.

    from mount import mount
    mount("demo", tree=<checkout>, draft=<folder>)      -> the modules, in a dict
"""
import importlib
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"


def mount(key, tree=PREVIEW, draft=None):
    sys.dont_write_bytecode = True
    for p in (os.path.join(tree, "tests"), tree):
        if p not in sys.path:
            sys.path.insert(0, p)
    pkg = importlib.import_module("sentient.hollow")
    ksp = importlib.import_module("sentient.hollow.kspec")
    kln = importlib.import_module("sentient.hollow.klines")
    if draft:
        base = os.path.join(draft, "sentient", "hollow")
        for p, sub in ((pkg, ""), (ksp, "kspec"), (kln, "klines")):
            d = os.path.join(base, sub) if sub else base
            if os.path.isdir(d):
                p.__path__.insert(0, d)                    # (the draft's module is found before the tree's)
    if key not in ksp.KINDS:                               # (not a stub of the tree yet: the next block id, for this run only)
        ksp.KINDS = tuple(ksp.KINDS) + (key,)
        row = importlib.import_module("sentient.hollow.kspec." + key).ROW
        row["block"] = dict(row["block"], id=471 + ksp.KINDS.index(key))
    try:
        has_lines = importlib.util.find_spec("sentient.hollow.klines." + key) is not None
    except (ImportError, ValueError):
        has_lines = False
    if key not in kln.KINDS and has_lines:
        kln.KINDS = tuple(kln.KINDS) + (key,)
    m = {}
    for name in ("kindspec", "captive_lines", "panel_text", "devices", "captive_mind", "ambient", "social", "economy"):
        m[name] = importlib.import_module("sentient.hollow." + name)
    try:                                                   # (load_kinds lists the tree's folder: a draft's module is imported here)
        m["dev"] = importlib.import_module("sentient.hollow.dev_" + key)
    except ModuleNotFoundError as e:
        if e.name != "sentient.hollow.dev_" + key:
            raise
        m["dev"] = None
    try:
        m["klines"] = importlib.import_module("sentient.hollow.klines." + key) if has_lines else None
    except ModuleNotFoundError:
        m["klines"] = None
    return m
