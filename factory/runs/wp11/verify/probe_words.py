"""Verifier probe: test_hollow.py's word scan (its FORBIDDEN list) and a wider list over the four new files and over
every string the engine sends for the stand-in kinds."""
import os, re, sys
ROOT = os.getcwd()
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
sys.dont_write_bytecode = True
import importlib.util
spec = importlib.util.spec_from_file_location("th", os.path.join(ROOT, "tests", "test_hollow.py"))
th = importlib.util.module_from_spec(spec)
sys.argv = [sys.argv[0]]
spec.loader.exec_module(th)
EXTRA = ("egg", "larva", "lactat", "milk", "implant", "gestat", "birth", "caul", "naked", "bare skin", "undress",
         "wet", "damp", "soak", "drench", "sweat", "cling", "kneel", "spread", "bent over", "child", "girl", "minor",
         "teen", "kill", "death", "dead", "corpse", "gore", "maim", "amput", "mutilat", "scar", "brand", "bleed",
         "blood", "torture", "punish", "pain", "scream", "hurt", "harm", "flesh", "skin", "breed", "pod", "sac ",
         "hatch", "membrane", "fluid", "strip")
FILES = ["sentient/hollow/panel.py", "sentient/hollow/panel_text.py", "sentient/hollow/alarm.py",
         "tests/test_hollow_panel.py"]
for f in FILES:
    txt = open(os.path.join(ROOT, f), encoding="utf-8").read().lower()
    for w in th.FORBIDDEN:
        for m in re.finditer(re.escape(w), txt):
            ctx = txt[max(0, m.start() - 30): m.end() + 30].replace("\n", " ")
            if not any(a in ctx for a in th.ALLOW):
                print("FORBIDDEN %-10s %s: ...%s..." % (w, f, ctx))
from sentient.hollow import panel_text as T
for s in T.all_strings():
    low = s.lower()
    for w in EXTRA:
        if w in low:
            print("player string has %-8r: %r" % (w, s))
print("done")
