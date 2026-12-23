MD = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/04_mind.md"
s = open(MD, encoding="utf-8").read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)
rep("`tests/test_hollow_kind.py --kind <key> --only U4,U-M,OWN` (`fp/wp31r`) |", "`tests/test_hollow_kind.py --kind <key> --only U4,U-M,U-W,OWN` (`fp/wp31r`; 3 s of CPU) |")
rep("though the player's words do reach her in the game (run; the same for `tap`) |", "though the player's words do reach her in the game (run for `phrase`; `tap` goes the same way) |")
rep("every `[defiant]` and every will mode has its `class`; none is called `talk`\n", "every `[defiant]` and every will mode has its `class`; none is called `talk` or `limp`\n")
rep("## 8. What is still moving, and still to come in this section\n", "## 8. What is still moving\n")
rep('''some in work (`kits`); re-check the lines named before you work round them.
''', '''some in work (`fp/kits`: `kindspec` will refuse modes named `talk` and `limp`); re-check the lines named before you work round them.
- `fp/v1txt` (the texts of v1's machines): `captive_mind.py` moves by about a dozen lines from 300 on, `PLAIN_WORDS` changes for `claustro`, `%(noun)s` in a memory becomes what she is held in (yours: the noun, as now).
''')
rep('''The kinds' runner `U-M` is the check that counts for yours.''', '''The kinds' runner `U-M` is the check that counts for yours; both suites are `kits`' to repair (its items U and Z).''')
open(MD, "w", encoding="utf-8").write(s)
print(s.count("\n") + 1, "lines,", max(len(x) for x in s.split("\n")), "longest")
