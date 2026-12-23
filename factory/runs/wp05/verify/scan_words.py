"""Scan WP-05's new test and tool files (outside the words suite's reach) with the words suite's own lists."""
import os, sys, re, io, tokenize
WT = os.getcwd()
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_words as W
files = ["tests/hollowstand.py", "tests/hivetwin.py", "tests/test_hollow_economy.py", "tools/hollow_economy.py",
         "sentient/hollow/economy.py", "sentient/hollow/beat2.py", "sentient/hollow/growth.py",
         "sentient/hollow/background.py", "sentient/hollow/ambient.py", "sentient/hollow/social.py",
         "tests/data/plan_meta_small.json"]
extra = re.compile(r"\b(?:naked|nude|undress\w*|breed\w*|lactat\w*|milk\w*|pregnan\w*|fertil\w*|ovum|ova|egg|eggs|"
                   r"larva\w*|implant\w*|womb|genital\w*|breast\w*|child|children|kid|kids|minor|minors|girl|girls|"
                   r"corpse|kill\w*|die|dies|died|death|dead|torture\w*|wet|damp|soak\w*|strip\w*)\b", re.I)
hits = 0
for f in files:
    text = open(os.path.join(WT, f)).read()
    for i, line in enumerate(text.splitlines(), 1):
        for name, rx in W.RULE_LISTS + (("caul/womb", W.CAUL_WOMB), ("extra", extra)):
            for m in rx.finditer(line):
                hits += 1
                print("%s:%d [%s] %r :: %s" % (f, i, name, m.group(0), line.strip()[:150]))
print("hits:", hits)
