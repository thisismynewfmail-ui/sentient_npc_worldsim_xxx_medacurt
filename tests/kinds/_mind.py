"""The mind of a kind as it is written (economy_minds.md 7): the check MIND of tests/test_hollow_kind.py - its row's `mind`, its
words module and its files, held against what the captive mind will do with them.

Hardly a rule is written here.  The suites that own them are asked themselves, about this kind alone: test_hollow_minds2 (the
row against the tables built from it, the word scans), test_hollow_lines (how many lines, none twice, the vocabulary),
test_hollow_words (every string of its files) - so there is one list of each, and a rule added there is asked here from that
day.  What a row may not say at all kindspec refuses at load; what another check proves by playing it stays with that check:
U-M (a mode is reached), U4 (a word does what its row says), U-W (a flag bears on the machine).  What is left over is here: the
lines nobody would miss, words that speak of another machine, a flag under a name the framework uses itself."""
import ast
import inspect
import os
import shutil
import tempfile
import types
from unittest import mock

from . import CM, D, KS, ROOT
from sentient.hollow import captive_lines as CL, social as SOC

# plain words (captive_mind.PLAIN_WORDS) that say what another machine does: a kind with such a mode writes words of its own
ANOTHERS = ("work", "walk", "hum", "break", "shield", "relive", "watch_gems", "silence", "speak", "calm", "claustro", "haze", "doze",
            "dream", "far", "enter")
FILES = ("sentient/hollow/kspec/%s.py", "sentient/hollow/%s.py", "sentient/hollow/klines/%s.py", "web/js/hollow/kind_%s.js",
         "web/js/hollow/pose_%s.js", "docs/hollow-kinds/%s.md")


def framework_names():
    """What the framework itself keeps in a woman's hold record (n.d["ahold"]): every name devices.py, captive_mind.py and
    social.py put in it or read off it, but the old kinds' will flags (a kind may have one of the same name: loom's `resist`)."""
    out = set()
    is_ah = lambda x: isinstance(x, ast.Name) and x.id == "ah"                                                # noqa: E731
    for mod in (D, CM, SOC):
        for x in ast.walk(ast.parse(inspect.getsource(mod))):
            if isinstance(x, ast.Subscript) and is_ah(x.value):
                out.add(getattr(x.slice, "value", None))
            elif isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and is_ah(x.func.value) and x.args:
                out.add(getattr(x.args[0], "value", None))
            elif isinstance(x, ast.Assign) and isinstance(x.value, ast.Dict) and any(is_ah(t) for t in x.targets):
                out |= {getattr(k, "value", None) for k in x.value.keys}
    return {x for x in out if isinstance(x, str)} - {flag for flag, _mode, k in CM._WILL if k in CM.V1_KIND_MODES}


# ====================================================================== the words, by the suites that own the rules
def by_their_owners(lines, thoughts, words, pains, persona, asked):
    """test_hollow_lines' checks of the tables and the vocabulary and test_hollow_minds2's word scans, over these words alone:
    what failed.  asked: the line keys that need lines and thoughts."""
    import test_hollow_lines as TL
    import test_hollow_minds2 as TM
    bad = []

    def told_by(suite):
        def check(ok, what):
            if not ok:
                bad.append("%s: %s" % (suite, what))
            return ok
        return check

    def table(li, th):
        return types.SimpleNamespace(LINES=li, THOUGHTS=th, LONGEST=CL.LONGEST, CATEGORIES=CL.CATEGORIES)

    def quiet(*a, **kw):
        pass
    nobody = table({}, {"mask_cover": ["a", "b", "c"]})
    with mock.patch.multiple(TL, check=told_by("test_hollow_lines"), CL=table(lines, thoughts), AL=nobody, CAPTIVE_KEYS=asked,
                             CAPTIVE_THOUGHTS=[k for k in asked if not k.startswith("sight.")], CAPTIVE_SPLIT={}, ALIEN_KEYS=[],
                             ALIEN_SPLIT={}, CASTE_KEYS=[], CASTES=(), V1_DEVICE_MODES={}), mock.patch.object(TL, "print", quiet, create=True):
        TL.table_checks()
        TL.content_checks()
        for _mod, k, x in TL.every_text():
            if TL.NO_MARK.search(x):
                bad.append("test_hollow_lines.NO_MARK: %s: %r" % (k, x))
            strange = sorted(set(TL.fields(x)) - set(TL.KNOWN))
            if strange:
                bad.append("%s: %r asks for %s; a line knows %s" % (k, x, strange, ", ".join(TL.KNOWN)))
    said = [x for v in lines.values() for p in v for x in p] + [x for v in thoughts.values() for x in v] + [persona, pains] + list(words)
    mind = types.SimpleNamespace(P_DEVICE={"strand": persona}, WORDS=dict(enumerate(words)), PAINS={0: pains}, _heard=quiet, _ambient=quiet)
    with mock.patch.multiple(TM, check=told_by("test_hollow_minds2"), CL=table({k: v for k, v in lines.items() if k.startswith("sight.")}, {}),
                             CM=mind, SOC=types.SimpleNamespace(RUMOURS=()), AMB=types.SimpleNamespace(WORDS=()), TEXTS=said), \
            mock.patch.object(TM, "print", quiet, create=True):
        TM.sec_words()
    return bad + ["the persona says %r (test_hollow_captive_mind.RULE_TEXT)" % x for x in TM.CMT.RULE_TEXT if x in persona]


def in_its_files(r):
    """test_hollow_words.judge over the kind's own files: (how many files, words the allow-list lets through, what it found)."""
    import test_hollow_words as TW
    at = os.path.abspath(inspect.getsourcefile(type(r.k)))              # (<tree>/sentient/hollow/dev_<key>.py)
    trees = (os.path.dirname(os.path.dirname(os.path.dirname(at))), ROOT)
    tmp, n = tempfile.mkdtemp(prefix="words_%s_" % r.kind), 0
    try:
        for i, rel in enumerate(FILES):
            rel = rel % (r.sp["module"] if i == 1 else r.kind)
            src = next((p for p in (os.path.join(t, *rel.split("/")) for t in trees) if os.path.isfile(p)), None)
            if src is not None:
                os.makedirs(os.path.dirname(os.path.join(tmp, rel)), exist_ok=True)
                shutil.copyfile(src, os.path.join(tmp, rel))
                n += 1
        fails, let, _counts, _missing = TW.judge(tmp, TW.Allow(os.path.join(ROOT, TW.ALLOW_FILE)))
        return n, len(let), ["%s:%d [%s] %r: %s" % (f[1], f[2], f[3], f[4], TW.excerpt(f[5], f[4])) for f in fails]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ====================================================================== the check
def check(r):
    def rule(bad, good):
        """One line for what holds, one a fault for what does not."""
        for x in bad[:8]:
            r.fail(x)
        if len(bad) > 8:
            r.fail("... and %d more of these" % (len(bad) - 8))
        if not bad:
            r.ok(True, good)
    n, let, found = in_its_files(r)
    rule(found, "the words suite finds nothing in its %d files (%d words let through by the allow-list)" % (n, let))
    if not r.k.holds and not r.k.passage:
        return r.skip("it holds nobody: no mind")
    import test_hollow_minds2 as TM
    kd, m, own = r.kind, r.mind, not r.v1_mind
    prefix = CM.LINE_KIND.get(kd, kd)
    modes = tuple(dict.fromkeys(tuple(CM._modes(kd)) + tuple(e[0] for e in (m.get("events") or {}).values() if own and e[0])))
    if own:
        rule(["test_hollow_minds2: %s" % " ".join(str(y) for y in x) for x in TM.row_against_tables(kd)],
             "its row is what the mind's tables hold: %d modes, %d events, their lines, hooks and will flags" % (len(modes), len(m.get("events") or ())))

    # -- her lines: the ones the mind looks for by itself, and the ones the row names
    first = [CM._mode_key(kd, "enter")] + (["sight." + kd] if own and (r.sp.get("amb") or {}).get("sight") else [])
    bad = ["no line %r: %s" % (x, "nobody who sees it work says a word of it (amb.sight)" if x.startswith("sight.") else "she is put in without a sound")
           for x in first if x not in CL.LINES]
    lines, thoughts = ({k: v for k, v in t.items() if k.startswith(prefix + ".") or k == "sight." + kd} for t in (CL.LINES, CL.THOUGHTS))
    named = {k for k in lines if k in thoughts}
    if own:
        named, there = {"%s.%s" % (prefix, x) for x in m.get("lines") or ()}, {k for k in lines if not k.startswith("sight.")}
        bad += ["klines/%s.py has %r and mind.lines does not name it: no suite asks after it" % (kd, x) for x in sorted(there - named)]
    rule(bad, "what is said first in it%s is there%s" % (", and at the sight of it," if len(first) > 1 else "",
                                                          "; mind.lines names every key of its words" if own else ""))

    # -- every word she says, thinks or is told
    words = {x: CM.WORDS.get((kd, x)) for x in modes}
    persona = CM.P_DEVICE.get(CM.PERSONA_KEY.get(kd, kd)) or ""
    pains = CM.PAINS.get(CM.PAIN_KEY.get(kd, kd)) or ""
    asked = sorted(k for k in named if k in lines) + [x for x in first if x.startswith("sight.") and x in lines]
    rule(by_their_owners(lines, thoughts, [x for x in words.values() if x], pains, persona, asked),
         "%d lines, %d thoughts, its modes' words, the pains and the persona pass the lines and the minds suites" % (
             sum(len(v) for v in lines.values()), sum(len(v) for v in thoughts.values())))
    if not own:
        return r.skip("what its row says of its mind: an old kind's is captive_mind's own branch (test_hollow_minds2.py M4)")
    bad = ["in the mode %r she is %r, which is said of another machine: klines/%s.py WORDS has nothing for it" % (x, CM.PLAIN_WORDS.get(x, x), kd)
           for x in words if not words[x] and x in ANOTHERS]
    if persona and not persona.startswith("You "):
        bad.append("PERSONA begins %r: it is said to her, 'You ...'" % persona[:24])
    rule(bad, "what is said of her there is said of this machine")

    # -- her will
    flags = list(dict.fromkeys((m.get("will") or {}).values()))
    theirs = framework_names()
    bad = ["the will flag %r is a name the framework keeps in her hold record itself" % x for x in flags if x in theirs]
    bad += ["mind.bg has no number for %r: out of the world her will is nothing" % x for x in flags if x not in (m.get("bg") or {})]
    bad += ["mind.reads does not say what %r does to the machine" % x for x in flags if not (m.get("reads") or {}).get(x)]
    s = r.sp.get("social") or {}
    if s.get("range") and s.get("adjacent") is None:
        bad.append("social.range is %g and social.adjacent None: she has no neighbours (social.range_of)" % s["range"])
    rule(bad, "her will (%s) has names, background numbers and readings of its own" % ", ".join(flags) if flags else "no will flag of its own")
