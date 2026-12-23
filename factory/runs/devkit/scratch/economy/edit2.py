import os
p="/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/03_economy.md"
s=open(p,encoding="utf-8").read()
def sub(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
# ---- 3 the gates
a=s.index("| `tests/test_hollow_kind.py --kind <key> --only U1"); b=s.index("| `tests/test_hollow_castes2.py --kind <key> --unit`")
s=s[:a]+'''| `tests/test_hollow_kind.py --kind <key> --only U1,U2,U3,U5,U8,U9,U-E,U-C,OWN` (`fp/wp31r`) | U1 `st0` = the row's `st`; U2 med fields move at `in` a gh (.005 or 10 %) and no others; U3 two days at x 20; U5 goods counted home; U8 one 1200 s step = 1200 of 1 s (.01); U9 no record I/O before the end; OWN your `tests/kinds/<key>.py`; U-C as the castes' gate |
| ... `--only U-E`: the economy | every place full of fit women, over 1 to 30 gh: each number of `makes` and `eats` x **places** at 2 % (a 0.0 is "by the event": your own file counts it); DIM x .75, SHED 0 or bank/.6, care 1; half a stock: half the goods; half a threshold: none; **at each `stops` rule nothing goes further and nothing is made** (or your file says why: `GOES_ON = {res: "why"}`) |
'''+s[b:]
sub("| `tests/test_hollow_registry.py` | the row's strict form, one Kind a row |","| `tests/test_hollow_registry.py` | the row's strict form, one Kind a row. 12 failures at 4bf2378 are not yours (`DK/scratch/server/registry_4bf2378.log`) |\n| `tests/test_hollow_floor2.py --kind <key>` (`fp/wp28`) | the vital floor with your `stops exit med session recovery`: `01_server.md` |")
sub("tone .005; hush .01; held hours .05) |","tone .005; hush .01; held hours .05). The self-test has 1 red on the preview (repaired on `fp/integ`) |")
# ---- 4 traps
sub('''3. **Goods come from a machine that stands.** `eco_units` replaces the engine's count: give 0 when stopped, out of supply or she fails. The other way round: a machine short of torque makes nothing and **goes on eating salt and water** (economy.py:2655), so give 0 there too, as the demo does.''',
'''3. **Goods come from a machine that stands, or from a woman who has stopped.** `eco_units` replaces the engine's count: give 0 when stopped, out of supply or she fails. Without it, a woman at her `stops` is counted on (pneuma, heat, salt), and a machine short of torque makes nothing and **goes on eating salt and water** (economy.py:2655). The skeleton's six lines cover all of it.''')
sub('''6. **`st.on` used for "somebody works here".** It is the switch: `running()` is False while it is falsy, so an empty machine never starts. Publish work under another key (`run`), and give `st0` `"on": True`.''',
'''6. **`st.on` used for "somebody works here".** It is the hive's switch: `running()` is False while it is there and falsy, so an empty machine never starts. Leave it out of `st` and `st0` (missing = on; `stop` and `ECO.resume` write it) and publish work under another key (`run`).''')
sub('''9. **A chore is open the moment the machine is built.** Supplies start full in `st0`; the castes' gate asks for it.''',
'''9. **A chore is open the moment the machine is built.** A supply starts empty, or the rule says `is False` or `!=` of a key that is not there (2.10, 2.12).''')
# ---- 5 the checklist
sub('''- [ ] `eco_units` is 0 when stopped, out of supply, short of its line; `None` otherwise''','''- [ ] `eco_units` is 0 when stopped, out of supply, short of its line, and leaves out a woman at her `stops`; `None` otherwise''')
sub('''- [ ] `st0` gives exactly the row's `st`, `on` is the switch and True, supplies full, no chore open''','''- [ ] `st0` gives exactly the row's `st` (no `on`), supplies full, no chore open''')
sub('''- [ ] `U1 U2 U3 U5 U8 U9 OWN`, castes `--kind`, E10, A12, twin: green on my tree''','''- [ ] `U1 U2 U3 U5 U8 U9 U-E U-C OWN`, castes `--kind`, E10, A12, twin: green on my tree''')
# ---- 6 what is moving
sub("## 6. What is still moving (10:35 UTC)","## 6. What is still moving (10:36 UTC)")
sub("Look at `$F/runs/kits/READY.md` and `kitc/READY.md` (neither exists yet), merge","Look at `$F/runs/kits/READY.md` and `kitc/READY.md` (they will say what has landed; neither exists yet), merge")
sub("| `fp/wp23` a2c2763 | `chores.py`, the castes, the unseen hand, `test_hollow_castes2.py --kind` |","| `fp/wp23` f63debe | `chores.py`, the castes, the unseen hand, `test_hollow_castes2.py --kind`; the names in 2.12 are final (`F/runs/wp23/interface.md`) |")
a=s.index("| `fp/wp28` 66c4e9c |"); b=s.index("| `fp/integ` 97c9df0 |")
s=s[:a]+'''| `fp/wp28` 56c0c1d | `F/runs/wp28/interface.md`: `med.draw_t` stamped, a second draw a day refused; drift of all deficits, calls, tone, titre in closed form (`tone_r` is the framework's; a kind that names `tone` in `med` or `recovery.rates` moves it itself); `recovery_for(need, gen, bleeding)`; injuries at work `med["inj"]` (labour kinds refuse her: "hurt") |
| `fp/kits` 2f68811 | in: `ECO.usable(dev)` (may the hive put someone here) beside `running`; `st.jam` counts only when it is `True` (a number is your own mask); `body.*`/`mind.*` entry clauses out of the world. To come: hook errors reported; `eco_signal`; `lower_end` floored; knowledge decay; `growth.wear(...)`; `may_arc` for a planned launch; hoard in `needs`; `stale:hands:<skill>`, `stale:lexicon:<town>`; an empty place's lock |
'''+s[b:]
sub("| `fp/wp31r` 7f61f73 | `test_hollow_kind.py` (U-E flows, U-W words, U-C chores and `--self-test` still to come) |","| `fp/wp31r` d01ac2e | `test_hollow_kind.py`: U-E, U-W, U-C are in; `--world` and `--self-test` to come |")
open(p+".new","w",encoding="utf-8").write(s); os.replace(p+".new",p)
L=s.split("\n"); print(len(L),"lines, longest",max(map(len,L)))
