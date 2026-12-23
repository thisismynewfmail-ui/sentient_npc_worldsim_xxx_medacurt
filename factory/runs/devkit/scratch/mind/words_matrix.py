"""Which list looks where, and which innocent words it hits: proven on the real scanner over samples in a temporary folder."""
import os, sys, tempfile, shutil
W = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/factory-next"
sys.path[:0] = [W, W + "/tests"]
sys.dont_write_bytecode = True
import test_hollow_words as TW, test_hollow_lines as TL, test_hollow_minds2 as TM, test_hollow_captive_mind as TC
print("PREFIX  ", sorted(TW.TH.FORBIDDEN)); print("ALLOW   ", TW.TH.ALLOW)
WORDS = {"rule word": "naked", "birth": "gave birth", "caul/womb": "womb", "strip": "strip"}
def spots(w):
    return {
        ("sentient/hollow/dev_x.py", "docstring"): '"""A machine. %s now."""\n' % w,
        ("sentient/hollow/dev_x.py", "comment"): 'A = 1  # a machine, %s now\n' % w,
        ("sentient/hollow/dev_x.py", "a string (label, line, log)"): 'A = "The machine %s now"\n' % w,
        ("sentient/hollow/dev_x.py", "a key-like string"): 'A = {"%s_line": 1}\n' % w.replace(" ", "_"),
        ("sentient/hollow/dev_x.py", "errors.report(...) text"): 'errors.report("the machine %s now")\n' % w,
        ("sentient/hollow/dev_x.py", "a name in code"): 'def draw_%s_line():\n    return 1\n' % w.replace(" ", "_"),
        ("web/js/hollow/kind_x.js", "js string"): "const a = 'The machine %s now';\n" % w,
        ("web/js/hollow/kind_x.js", "js comment"): "// the machine %s now\nconst a = 1;\n" % w,
        ("web/js/hollow/kind_x.js", "js name"): "function draw%sLine() { return 1; }\n" % w.replace(" ", "").capitalize(),
        ("docs/hollow-kinds/x.md", "docs text"): "# X\n\nThe machine %s now.\n" % w,
        ("tests/kinds/x.py", "tests/kinds"): '"""The machine %s now."""\n' % w,
    }
rows = {}
for lab, w in WORDS.items():
    for (path, where), text in spots(w).items():
        t = tempfile.mkdtemp()
        os.makedirs(os.path.dirname(os.path.join(t, path)))
        open(os.path.join(t, path), "w").write(text)
        fails, _, _, _ = TW.judge(t, TW.Allow("/nonexistent"))
        rows.setdefault(where, {})[lab] = "HIT" if fails else "-"
        shutil.rmtree(t)
print("%-32s" % "" + "  ".join("%-10s" % x for x in WORDS))
for where, r in rows.items():
    print("%-32s" % where + "  ".join("%-10s" % r[x] for x in WORDS))
inn = """lustre lustrous luster cluster clustered abreast breastbone breastplate cauliflower cauldron caulk wombat drape scrape sexton sextant sixty groped thong thongs arouse
arouse-suspicion seduced bedroom virgin-wool intimate lovers beloved kissed thigh thighs buttock groin bosom crotch hip lap breed breeding breeze fertile rapeseed rapids grapes nudge nude ovary oval
stripe striped strip stripped stripling undress address molested unmolested intercourse pregnant expectant panties pants midwife with-child childhood cool cooler okay guys girl lass maiden
branded brand-new brand scar scarce scarf marked the-mark mark-the-hour a-mark remark egg eggs larva ova wet damp clinging sheen mist soaked drip mother daughter child children son baby grandmother sexless caress caresses flirt whore lust lusty""".split()
print("\nword -> hit by (words suite: rules / caul+womb / strip / lavage-wet) (lines suite: own lines and thoughts) (M7: sight.*, WORDS, PAINS)")
for w in inn:
    x = w.replace("-", " ")
    a = [n for n, rx in TW.RULE_LISTS if rx.search(x)] + [n for n, rx in (("caul", TW.CAUL_WOMB), ("strip", TW.STRIP), ("LAVAGE", TW.WET)) if rx.search(x)]
    ws = set(TL.WORD.findall(x))
    b = [n for n, s in (("sexual", TL.SEXUAL), ("girls", TL.NOT_GIRLS), ("modern", TL.MODERN)) if ws & set(s)] + [n for n, rx in (("birth", TL.BIRTH), ("strip", TL.STRIP), ("mark", TL.NO_MARK)) if rx.search(x)]
    c = [n for n, rx in (("sexual", TM.SEXUAL), ("girls", TM.GIRLS), ("strip", TM.STRIP), ("birth", TM.BIRTH), ("wet", TM.WET), ("generation", TM.GENERATION)) if rx.search(x)]
    print("%-18s words:%-24s lines:%-16s M7:%s" % (x, "+".join(a) or "-", "+".join(b) or "-", "+".join(c) or "-"))
