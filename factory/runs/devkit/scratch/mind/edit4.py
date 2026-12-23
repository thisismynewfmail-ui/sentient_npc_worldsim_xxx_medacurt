T = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/tree/"
MD = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/04_mind.md"
def edit(p, pairs):
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        assert s.count(a) == 1, (p[-30:], s.count(a), a[:80])
        s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)
NEW = "The plates stopped dead under my hands and the machine listened for whoever had pressed false"
edit(T + "sentient/hollow/kspec/demo.py", [("I pressed a false beat for a machine and it stopped dead and listened", NEW)])
edit(T + "sentient/hollow/dev_demo.py", [
('''        if err < 0.5 <= st["err"] and _ready(H, n, "catch_r", 30.0):
            ev.append("catch")
''', '''        if err < 0.5 <= st["err"] and _ready(H, n, "catch_r", 30.0):
            self._all(H, dev, "catch")                            # (the DEVICE's number: it crosses in whichever woman's second it is)
'''),
('''    def _in_step(self, dev, slot, H):
''', '''    def _all(self, H, dev, word):
        """A word for every seat, her own too: her mind reads rt["ev"] right after this tick, the others' in their next second."""
        for nid in dev.get("occ") or ():
            rt = getattr(H.s.npcs.active.get(nid) if nid else None, "ahold_rt", None)
            if isinstance(rt, dict):
                rt.setdefault("ev", []).append(word)

    def _in_step(self, dev, slot, H):
''')])
edit(T + "tests/kinds/demo.py", [('any("false beat" in m for m in a.memories)', 'any("pressed false" in m for m in a.memories)'),
                                 ('''    ctx.check("catch" in a.events, "the machine catches her''', '''    ctx.check("catch" in a.events and "catch" in b.events, "every seat feels it when the machine catches her''')])
edit(MD, [
('"I pressed a false beat for a machine and it stopped dead and listened", -0.55, 0.6)),', '"%s", -0.55, 0.6)),' % NEW),
('no full stop at the end**: "I pressed a false beat for a machine and it stopped dead and listened".', 'no full stop at the end**: "%s".' % NEW),
('''        if err < 0.5 <= dev["st"]["err"] and _ready(H, n, "catch_r", 30.0): ev.append("catch")            # a crossing, never a state
''', '''        if err < 0.5 <= dev["st"]["err"] and _ready(H, n, "catch_r", 30.0): self._all(H, dev, "catch")    # a crossing, never a state; a DEVICE's number crosses in one woman's second: tell every seat
'''),
("| crossings and clocks, plus a floor of 20-40 real seconds kept in `n.ahold_rt` (`_ready`): the clock may run 60 times as fast |",
 "| crossings and clocks, plus a floor of 20-40 real seconds kept in `n.ahold_rt` (`_ready`): the clock may run 60 times as fast. And a number of the DEVICE crosses its line in whichever woman's second it is: her neighbour got the word that was meant for her (run) - send it to every seat (`_all`) |"),
])
