"""WP-27 verifier probe: the words suite's lists over the five WP-27 files (the suite itself does not scan tools/).
Prints every hit with its line, so each can be read against the boundaries (rule statements vs content)."""
import os, re, sys
WT = sys.argv[1]
sys.path.insert(0, WT); sys.path.insert(0, os.path.join(WT, "tests"))
sys.dont_write_bytecode = True
import test_hollow_words as W
FILES = ["tools/hollow_devices_gallery.mjs", "tools/hollow_people_gallery.mjs", "tools/hollow_tour.mjs", "tools/hollow_ui_shots.mjs", "tests/test_hollow_tools.py"]
extra = re.compile(r"\b(?:kneel\w*|naked|nude|nudity|undress\w*|breast\w*|genital\w*|egg\w*|pregnan\w*|birth\w*|hatch\w*|womb|caul|sac|pod|blood|gore|wound\w*|scar\w*|burn\w*|child\w*|girl\w*|young)\b", re.I)
for f in FILES:
    for i, line in enumerate(open(os.path.join(WT, f), encoding="utf-8"), 1):
        hits = []
        for name, rx in W.RULE_LISTS:
            for m in rx.finditer(line):
                hits.append(name + ":" + m.group(0))
        for name, rx in (("caul/womb", W.CAUL_WOMB), ("strip", W.STRIP), ("wet", W.WET)):
            for m in rx.finditer(line):
                hits.append(name + ":" + m.group(0))
        for m in extra.finditer(line):
            hits.append("extra:" + m.group(0))
        if hits:
            print("%s:%d [%s] %s" % (f, i, ", ".join(sorted(set(hits))), line.strip()[:220]))
