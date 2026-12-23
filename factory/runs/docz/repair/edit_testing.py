"""Two rows of docs/testing.md the verifier named in passing: the helpers' sentence (hivewalk.py serves one suite) and the
economy closer's row (two of its checks were not in it).  Every old text must stand exactly once."""
import textwrap

P = "/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-docz/docs/testing.md"
t = open(P, encoding="utf-8").read()
old1 = """The Hollow's suites with no world share two helpers: `tests/hollowstand.py` (a stand-in session and manager with the
real `Devices` and logistics and a clock, v1 and v2 hive records - the v2 one from a trimmed plan in `tests/data/` -,
women held in and out of the world, stand-in kinds, `run` to move the clock) and `tests/hivewalk.py` (walkers over a v2
hive's plan by nav.py's own moves).
"""
new1 = ("Several of the Hollow's suites with no world share `tests/hollowstand.py` (a stand-in session and manager with the "
        "real `Devices` and logistics and a clock, v1 and v2 hive records - the v2 one from a trimmed plan in `tests/data/` "
        "-, women held in and out of the world, stand-in kinds, `run` to move the clock). `tests/hivewalk.py` (walkers over "
        "a v2 hive's plan by nav.py's own moves) serves the generator's suite, `tests/test_hive_gen2.py`.")
f = textwrap.fill(new1.replace("`tests/data/` -,", "`tests/data/`\x01-,"), width=120, break_long_words=False,
                  break_on_hyphens=False).replace("\x01", " ") + "\n"
old2 = "(at every beat size, inside a dark deck's grace too; kept while warm); the stocks' demand and the gel over the hours"
new2 = ("(at every beat size, inside a dark deck's grace too; kept while warm), a Cocoon beside it keeping its woman; the care "
        "reserve counting a woman moved into a care place from her arrival; the stocks' demand and the gel over the hours")
for old, new in ((old1, f), (old2, new2)):
    assert t.count(old) == 1, (t.count(old), old[:80])
    t = t.replace(old, new)
for ln in f.split("\n"):
    assert len(ln) <= 121 and not ln.strip().startswith(("- ", "+ ", "* ", "-,", "> ", "# ", "|")), ln
open(P, "w", encoding="utf-8").write(t)
print("written")
