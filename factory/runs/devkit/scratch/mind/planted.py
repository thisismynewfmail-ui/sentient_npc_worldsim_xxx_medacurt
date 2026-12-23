"""The one-kind gate turned red: copies of the demo's files with one fault each; prints which checks catch it."""
import os, re, shutil, subprocess, sys, tempfile
D = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind"
K, V, L = "sentient/hollow/kspec/demo.py", "sentient/hollow/dev_demo.py", "sentient/hollow/klines/demo.py"
FAULTS = [
    ("a gaze that is none", K, '"up", None)', '"neighbour", None)'),
    ("a feeling that is none", K, '("fear", 0.2, "the plates', '("terror", 0.2, "the plates'),
    ("an event mode without signs", K, '"catch": ("panic", 3.0', '"catch": ("flinch", 3.0'),
    ("a bare % in a memory", K, "stopped dead and listened", "lost 5 % of its beat"),
    ("a line key left out of the row", K, '"step", "phrase"),', '"step"),'),
    ("no words for an event-only mode", K, '"words": {"watch": "watching the lamp over the bench", "sag"', '"words": {"sag"'),
    ("a flag named like a framework key", K, '"will": {"falter": "falter", "skew": "skew"}', '"will": {"falter": "last", "skew": "skew"}'),
    ("reads without the factor", K, "her beats x (1 - 0.5 falter)", "she presses less"),
    ("a [defiant] mode without its class", K, '"class": {"falter": "resisting", "skew": "resisting"}', '"class": {"falter": "resisting"}'),
    ("three pairs", L, '        ("Take my hands off those. I\'ll put them where I please.", "Get my hands off those damned plates. I\'ll put them where I please."),\n        ("It sat me down like a guest at supper. I\'m no guest of yours.", "It sat me down like a guest at supper. I\'m no bloody guest of yours."),\n', ''),
    ("a line too long", L, "Somewhere it's morning. Somewhere there's bread in an oven.", "Somewhere it's morning, and somewhere there's bread in an oven, and somebody I love is burning it and thinking of me and cursing."),
    ("strip", L, "Shake it out. It passes. It always passes.", "They'll strip the seat off its bolts before I stop."),
    ("a girl", L, "Two of us make a better clock than they deserve.", "Two girls make a better clock than they deserve."),
    ("modern slang", L, "I heard you. We all heard you. Don't go far.", "Okay. I heard you. Don't go far."),
    ("a mark on her", L, "Look at their hands. All together. Not one of them looks up.", "Look at their wrists. They've been marked like casks."),
    ("an unknown name in braces", L, "Do you know {town}? The mill, the three elms? Say you know it.", "Do you know {village}? Say you know it."),
    ("an *action*", L, "Too fast - slower, slower, I can't keep hold of it!", "*sobs* I can't keep hold of it!"),
    ("the same line twice", L, "Let me up! I only want to stand up!", "It won't stop. It won't let me stop. Somebody - please!"),
    ("a list for a pair", L, '("My fingers have locked. Give me a moment. One moment.", "My fingers have locked - give me one damned moment, will you."),', '["My fingers have locked. Give me a moment. One moment.", "My fingers have locked - give me one damned moment, will you."],'),
    ("damp in PAINS", L, "the bar across the bench and the plates", "the damp bench and the plates"),
    ("a mother in sight.*", L, "One of them is a hair behind the rest. Good for her.", "One of them could be my mother."),
    ("WORDS with 'she'", L, "pressing false beats and keeping her face still", "pressing false beats while she keeps still"),
    ("WORDS for a mode that is none", L, '"panic": "panicking at the plates",', '"panics": "panicking at the plates",'),
    ("a key of another kind", L, '"demo.enter": [\n        ("A row', '"frame.enter": [\n        ("A row'),
    ("PERSONA over two lines", L, "goes wrong. You can press", "goes wrong.\\nYou can press"),
    ("a comment with a banned word", V, "# one call site a flag", "# (a naked call site)"),
    ("a flag never read", V, 'KS.will(ah, "skew", SKEW_BG)', '0.0'),
    ("a reader left out", K, '"readers": {"falter": "Demo.tick", "skew": "Demo.tick"}', '"readers": {"falter": "Demo.tick"}'),
    ("a reader that does not read", K, '"skew": "Demo.tick"}', '"skew": "Demo.scores"}'),
    ("a reader that is nowhere", K, '"skew": "Demo.tick"}', '"skew": "Demo.tock"}'),
    ("no PAINS", L, 'PAINS = "', 'PAINS = "" and "'),
    ("a syntax slip in klines", L, '"demo.enter": [\n        ("A row', '"demo.enter": [\n        ("A" 1 row'),
]
only = sys.argv[1:]
for name, rel, a, b in FAULTS:
    if only and not any(x in name for x in only):
        continue
    t = tempfile.mkdtemp(prefix="plant_")
    shutil.copytree(D + "/tree", t + "/tree")
    p = os.path.join(t, "tree", rel)
    s = open(p, encoding="utf-8").read()
    assert a in s, name
    open(p, "w", encoding="utf-8").write(s.replace(a, b, 1) if name != "a flag named like a framework key" else s.replace('"falter": "falter"', '"falter": "last"').replace('"reads": {"falter"', '"reads": {"last"').replace('"readers": {"falter"', '"readers": {"last"').replace('"bg": {"falter"', '"bg": {"last"'))
    r = subprocess.run([sys.executable, "-B", D + "/check_mind.py", "--kind", "demo", "--draft", t + "/tree"], capture_output=True, text=True)
    out = [x for x in r.stdout.split("\n")]
    red = []
    for i, x in enumerate(out):
        if x.startswith("FAIL ") or (x.startswith("note ") and "R-5" not in x):
            red.append(x[:110] + (" || " + out[i + 1].strip()[:120] if i + 1 < len(out) and out[i + 1].startswith("       ") else ""))
    if not out[-2:-1] or "failure(s)" not in out[-2]:
        red.append("refused at import: " + (r.stderr.strip().split("\n") or ["?"])[-1][:260])
    print("%-38s rc %d  %s" % (name, r.returncode, "\n".join(("" if i == 0 else " " * 45) + x for i, x in enumerate(red)) or "NOT CAUGHT"))
    shutil.rmtree(t)
