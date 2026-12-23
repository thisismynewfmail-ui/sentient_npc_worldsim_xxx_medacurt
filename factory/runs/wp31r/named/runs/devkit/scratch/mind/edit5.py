MD = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/04_mind.md"
G = "/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/demo/mind/check_mind.py"
def edit(p, pairs):
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        assert s.count(a) == 1, (p[-14:], s.count(a), a[:100])
        s = s.replace(a, b)
    open(p, "w", encoding="utf-8").write(s)

edit(G, [
('''fac = re.compile(r"x \\(1 [-+] \\d*\\.?\\d+ (\\w+)\\)")
odd = [f for f in flags if (fac.search(mind["reads"].get(f, "")) or [None, None])[1] != f]
''', '''fac = r"x\\s*\\(\\s*1\\s*-\\s*(?:(\\d*\\.?\\d+)\\s*\\*?\\s*)?%s\\s*\\)"                # (the kinds' runner's own: tests/test_hollow_kind.py FACTOR)
odd = [f for f in flags if not re.search(fac % re.escape(f), mind["reads"].get(f, ""))]
'''),
('''"mind.reads without a factor 'x (1 - 0.35 flag)' (a full one: 1.0): the kinds' runner cannot measure it, so your own checks(ctx) must"''',
 '''"mind.reads without a factor 'x (1 - 0.35 flag)': the kinds' runner (U-W) then asks only that something changes; measure it in your own checks(ctx)"'''),
])

edit(MD, [
# --- head
('''Read on `factory-next` f43b66c (nothing below changed
with the stubs, 4bf2378). Everything is''', '''Read on `factory-next` f43b66c, re-checked at
66dabc8 (the stubs of the 33 kinds; the registry suite over 47 kinds: trap 2 changed). Everything is'''),
# --- skeleton
('''        "bg": {"falter": 0.15, "skew": 0.05},                                            # out of the world: the flag's constant
''', '''        "readers": {"falter": "Demo.tick", "skew": "Demo.tick"},                         # who reads it: a LIVE kind must name a function for each flag (trap 2)
        "bg": {"falter": 0.15, "skew": 0.05},                                            # out of the world: the flag's constant
'''),
('''DONE = {("demo", "steady"): "The plates slow. Four pairs of shoulders come down."}                                                                                # (key, verb), <= 140
LOG = {("demo", "skew"): "Beat false at place {slot}: {v} in 100. Gears inspected. No fault found."}                                                              # (key, log key), {plain} fields
```
''', '''DONE = {("demo", "steady"): "The plates slow. Four pairs of shoulders come down."}                                                                                # (key, verb), <= 140
LOG = {("demo", "skew"): "Beat false at place {slot}: {v} in 100. Gears inspected. No fault found."}                                                              # (key, log key), {plain} fields
```

### 1.4 `tests/kinds/<key>.py`: what the runner cannot know from the row (whole file: `DK/demo/mind/tree/tests/kinds/demo.py`)

Run on `fp/wp31r` d01ac2e with `--only U1,U4,U-M,U-W,U7,U9,OWN`: 27 ok, 3 skipped, the one FAIL is "its row is not live"; 8 seeds. The 17 scenes of the runner reached six of the seven modes and four of the six words by themselves.

```python
REACH = {"catch": _spoils, "cramp": _worn, "whisper": _talks, "step": _in_time, "phrase": _heard}    # event word | mode | fx | "verb:<verb>": fn(bed, her, t), called before each second of 90
def _spoils(bed, her, t): her.pin(skew=1.0)                          # bring about the CAUSE, never the answer
def _talks(bed, her, t):                                             # a mode that needs a fellow: put her in, and give the percept by hand at the seats' REAL distance (a bed has no eyes; the
    if t == 0: bed.mate = bed.put("rested")                          # runner's own fellow is seen at 1.8 m, too far for a bench of 1.2 m)
    her.n.percepts = [{"kind": "person", "id": bed.mate.nid, "dist": 1.2, "held": bed.dev["kind"], "taken": bed.hive["id"], "name": "Else"}]
def _in_time(bed, her, t): ...; her.ah["chime_t"] = bed.now - 101.0  # a word on a clock longer than 90 s: move the clock
def _heard(bed, her, t):
    if t == 3: her.n.ahold_rt.setdefault("ev", []).append("phrase")  # the player's words: trap 21
def checks(ctx):                                                     # each flag's factor by your own number, bg's closed form, the machine's one great moment
    ctx.near("falter 1 against 0, her beats", _factor(ctx, "falter", lambda her: her.ah["beats"]), 0.5, rel=0.05)          # two beds, ctx.bed(mind=False), her.pin(falter=0.0 / 1.0), 100 s
    return ctx.results
```
'''),
# --- the table
('''| `reads` | {flag: text} | write the factor as `x (1 - 0.35 falter)`, also a full one (`x (1 - 1.0 silence)`): the kinds' runner measures it within 5 % (`U-W`, announced; section 8) |
| `readers` | {flag: "Class.method"} | optional; only `tests/test_hollow_registry.py` R-5 reads it, and it fails on the right code today: **leave it out** (trap 2) |
''', '''| `reads` | {flag: text} | write the factor as `x (1 - 0.35 falter)`, also a full one (`x (1 - silence)`): the runner's `U-W` plays the same game hour with the flag at 1 and at 0 and wants that ratio, ± .05, in what the row `makes`; if nothing it makes moved, in any number of the device, her hold, med or body. A text without the factor (`x (1 + ...)` too): it only wants something to change |
| `readers` | {flag: "Class.method" or "function"} | the function of your module that reads the flag. **A live kind names every one** (`test_hollow_registry.py`, `factory_shared`, since 66dabc8), and that function's own source holds the literal `will(ah, "<flag>"` or `ah.get("<flag>"` (R-5): not `her.ah`, not a constant for the name, not a helper it calls (run) |
'''),
# --- will flags
('''In the runner (`fp/wp31r` 7f61f73) `her.set/pin(hope=1)` now means the FLAG where the kind has one,''', '''In the runner `her.set/pin(hope=1)` means the FLAG where the kind has one,'''),
# --- section 5
('''| every event word once, with its mode, feelings, memory; every word you emit is in the table | `U4` | the same; a rare word: `REACH = {"catch": lambda bed, her, t: her.pin(skew=1.0)}` in `tests/kinds/<key>.py` |
| each flag 1.0 against 0.0 changes what the device does by the factor in `reads` ± 5 %; `bg` the same out of the world | `U-W` (announced, not in the runner at 7f61f73) | until then: `run_demo.py`'s way, two beds, `her.pin(falter=1.0)` / `0.0`, in your `checks(ctx)` |
''', '''| every event word once, with its mode, feelings, memory; every word you emit is in the table | `U4` | the same; a rare word or mode: `REACH` (1.4) |
| each flag 1.0 against 0.0 changes what the device does by the factor in `reads`; out of the world the same as in it at `bg`'s constant, ± 5 % | `U-W` | the same |
| a live kind: every key of `mind.lines` with 4 pairs and 3 thoughts, PERSONA, PAINS, WORDS written, every flag in `readers`; a kind with `live: False`: **no mind, no verbs, no words at all** | `test_hollow_registry.py` `factory_shared` | `check_mind.py`; `live: True` comes in the same commit as the words |
'''),
('''| every `readers` method holds the literal `ah.get("<flag>"` | `test_hollow_registry.py` R-5 | trap 2 |
''', '''| each function in `readers` holds the literal call | `test_hollow_registry.py` R-5 | `check_mind.py`, by the suite's own function; trap 2 |
'''),
# --- traps
('''| 2 | `test_hollow_registry.py`: "demo: Demo.tick reads the will flag falter (WILL_READS)" red although it does (run) | R-5 looks for `ah.get("falter"`, the design wants `KS.will(ah, "falter", bg)`. Leave `readers` out until R-5 is repaired: nothing else reads it, `U-W` proves the reading |
''', '''| 2 | `test_hollow_registry.py` red: "will flags nothing reads: ['falter']", or "Demo.tick reads the will flag falter (R-5: WILL_READS)" although it does | **Changed at 66dabc8** (this section said "leave `readers` out" until 10:40 UTC): name every flag there; `KS.will(ah, "falter", bg)` now counts, written out in the named function itself. A tree older than that knows only `ah.get("falter"`: merge `factory-next` |
'''),
('''| 20 | From the verifiers:''', '''| 21 | The runner: "'phrase' of mind.events never reached anyone", though the player's words do reach her in the game (run; the same for `tap`) | its listener counts what `tick` returns and `rt["ev"]`, not `ah["phrase_ev"]` / `ah["tap_ev"]` (`fp/wp31r` d01ac2e; reported). Until it does: the last line of `REACH` in 1.4 |
| 20 | From the verifiers:'''),
# --- checklist
('''- [ ] `reads` in the runner's form; `bg` for each flag, and `bg()` uses the same constants
''', '''- [ ] `reads` in the runner's form, `readers` with the function that holds the literal call; `bg` for each flag, and `bg()` uses the same constants
'''),
('''- [ ] `tests/kinds/<key>.py`: `REACH` for rare events, your own check of each flag's factor; `--only U4,U-M,OWN` green
''', '''- [ ] `tests/kinds/<key>.py`: `REACH` for rare events and modes, your own check of each flag's factor; `--only U4,U-M,U-W,OWN` green on three seeds (`FUZZ_SEED=11`)
- [ ] `live: True`, the mind, the words and `tests/kinds/<key>.py` in one commit (section 5)
'''),
# --- moving
('''- `tests/test_hollow_kind.py` (`fp/wp31r`): the options are fixed (`$F/runs/wp31r/interface.md`), the runner itself was not merged at 10:05 UTC; `her.pin(hope=...)` for flags is being repaired there.
- R-5 (trap 2), `devices.py:1340`'s docstring, trap 7's frozen flag: reported to the coordinator; re-check the lines named before you work round them.
''', '''- `tests/test_hollow_kind.py` (`fp/wp31r`): the options are fixed (`$F/runs/wp31r/interface.md`); not merged at 10:35 UTC. Take it with `git show fp/wp31r:tests/test_hollow_kind.py` (and `tests/kinds/__init__.py`, `specs.json`).
- `devices.py:1340`'s docstring, trap 1's `talk`, trap 5's `%`, trap 7's frozen flag, trap 21's listener: reported to the coordinator, some in work (`kits`); re-check the lines named before you work round them.
'''),
])
s = open(MD, encoding="utf-8").read()
# (trap 21 stands before trap 20 above only for the edit's sake: put them in order)
L = s.split("\n")
i = next(k for k, x in enumerate(L) if x.startswith("| 21 | The runner"))
assert L[i + 1].startswith("| 20 | From the verifiers")
L[i], L[i + 1] = L[i + 1], L[i]
open(MD, "w", encoding="utf-8").write("\n".join(L))
print(len(L), "lines")
