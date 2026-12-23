
## 4. Traps

1. **It eats twenty times too much, or leaves debts.** The row's number is an event's, the settle takes it per woman-hour (2.5). 0.0 in the row, pay with `needs` or `ECO.draw`.
2. **A line is twice as high as it should be.** `work()` put a line the settle makes already. Never `LG.put` a line named in `makes`.
3. **Goods come from a machine that stands.** `eco_units` replaces the engine's count: give 0 when stopped, out of supply or she fails. The other way round: a machine short of torque makes nothing and **goes on eating salt and water** (economy.py:2655), so give 0 there too, as the demo does.
4. **Near and far do not match.** Causes met so far: `if rate > 0` instead of a share (strain .110 for .104 after a starving day: the gate is red, `v_rate_gt0.py`); rounding inside the rule; `H.now()` in a long step; a loop over seconds; a limit not cut inside the step; goods still riding counted as lost (use `LG.pipeline`).
5. **`stop` drains a line, `break` does not.** With its only maker *broken* a line counts as "not made here" and freezes for good: after 48 gh torque .6 (broken) against 0 (stopped) (economy.py:1102, 2411; `v_broken_line.py`; reported). Test the cascade of your sabotage with `stop`. Reported too: `stale:alloc` never ends (3794, cleared nowhere).
6. **`st.on` used for "somebody works here".** It is the switch: `running()` is False while it is falsy, so an empty machine never starts. Publish work under another key (`run`), and give `st0` `"on": True`.
7. **After a restart it still stands, or a grounded nerve stays.** You set `st.on` alone. Call `ECO.resume(dev, by, hive=hive)` with the hive; a held line needs `ECO.mend` (the `service` chore).
8. **A chore pays or stores twice.** `fn` drew its `needs`, or put away the goods it should return.
9. **A chore is open the moment the machine is built.** Supplies start full in `st0`; the castes' gate asks for it.
10. **The exit never fires, or fires for everyone out of sight.** It reads `dev.st`, `dev.proc` or `ah.*` (2.10). Use `med.*`, or a `note`.
11. **The Lexicon learns nothing.** `learn("lexicon" | "home" | "hands", x)` needs the town or the skill as `sub`. Knowledge decays by `kits`' settle, never by your code.
12. **Goods vanish.** The tray is full (belts under torque .3, or a harness without `logi.beat`), or the bank is at its cap: look in `eco["stats"]["spill"]`. A fluid named in `tray` never lands there.
13. **SHED does not stop it.** In a hive whose doctrine wants your kind it sheds one band later. Test with a neutral doctrine and with yours.
14. **"A fault halves it" fails.** `mx` is held at .6 from below, the half is seldom reached.
15. **Your sabotage starves two decks and the Cantor adds women.** A machine that makes power must have `power` in `makes`, or its tags reach its own deck only and the shortage looks like the hive's own.
16. **A woman is still in her place after her goal.** The goal must lower her end (`devices.lower_end`), not only stop the work. `math.floor(t * 10) / 10` until `kits`: it rounds to a tenth, sometimes up, and the monitor undoes a rise.
17. **"She did not come back to my machine".** Freed, returned and rescued women go to rest, never to work; recovery kinds never take a healthy one. Seat her in your test yourself.
18. **A nerve or a strike works only when watched.** The settle reads `ah.ns` and `ah.strike`, and out of the world there is no `ah`: nerve .40 watched, 1.0 not (`v_more.py`). `kits` brings the hook `eco_signal`; keep a level that lasts in `sm["med"]`.
19. **The beat gets slow.** `ECO.put` outside the settle costs 8 to 41 µs: once a turn in `work()`, never per woman and tick. The near beat has 3 ms for the whole hive.
20. **A check of yours flickers.** Measure over whole beats and at least 2 gh, after a first settle (it spills the founding surplus); a tag needs .5 gh and one beat to lapse.
21. **A wounded alien makes women work.** Never let a fight, a mending or an alarm raise what the hive needs of them. Never read a tag's `by` to tell an alien who did it.
22. **An exception in an `eco_*` hook is silent today**: your kind quietly runs at the row's default. Call the hook once directly in your own test.

## 5. Checklist

- [ ] every number in `makes` and `eats` is per working woman and gh; the rest is 0.0 and paid at its event (2.5)
- [ ] lines come from the row alone; `work()` puts stocks, `ECO.learn` with its `sub` teaches knowledge
- [ ] sap, pneuma, charge I need: `ECO.level` asked first, `ECO.draw_line` paid
- [ ] `eco_units` is 0 when stopped, out of supply, short of its line; `None` otherwise
- [ ] `st0` gives exactly the row's `st`, `on` is the switch and True, supplies full, no chore open
- [ ] one function changes her body; `tick` and `bg` call it with the same worked hours; no rounding, no loop, no `H.now()`
- [ ] every limit inside a step is cut: supply, goal, her end, cap
- [ ] `stops`, SHED, DIM, stop and jam: nothing is done to her; she sits, she is never held tighter
- [ ] `med` lists every field that moves, with `in` a gh and `cap`; `med_drift` False unless I do the healing myself
- [ ] draws: `med.draw_t` stamped (until `fp/wp28` is in); second draw in a day impossible
- [ ] `session` has a `cap_h`, or `session_s` gives clock s; a goal calls `lower_end`; `session_done` runs once, also with `n` None
- [ ] `entry`, `exit`, `stops` read `med.*`, `notes.*`, `held_h`, `hive.*` only; the exit's kinds are gentler than mine
- [ ] `fit.apt` names a grade that makes sense for the work; `hist` my own notes
- [ ] `note` once per event; pairs, sums and hearts reported with 2.11's calls
- [ ] chores: `restart`, `unjam`, mine; `fn` returns True or goods; needs not drawn by me
- [ ] each sabotage: effect key from 2.9, ends by a chore, tags right, the twin shows nobody worse off
- [ ] loot leaves the care reserve; nothing of hers is hive goods
- [ ] care kinds: `care=True`, `shed` 5, a dark deck keeps her while cells last
- [ ] `U1 U2 U3 U5 U8 U9 OWN`, castes `--kind`, E10, A12, twin: green on my tree
- [ ] the stub's numbers I changed are in `doc_delta.md` and in `docs/hollow-kinds/<key>.md`

## 6. What is still moving (10:35 UTC)

Look at `$F/runs/kits/READY.md` and `kitc/READY.md` (neither exists yet), merge `factory-next`, run section 3 again before your last gate.

| branch | what will change for this section |
|---|---|
| `fp/wp30` 6725e32 | the v2 beat in the game: dispatch, `init_eco`, `logi.beat` and `after_beat`, `on_block_broken` |
| `fp/wp23` a2c2763 | `chores.py`, the castes, the unseen hand, `test_hollow_castes2.py --kind` |
| `fp/wp28` 66c4e9c | the framework stamps `med.draw_t` and refuses a second draw a day (`_refuse`); drift of hb, plt, tone, calls, titre by closed forms; tone by `kindspec.tone_day` unless your `med` or `recovery.rates` names tone; `recovery_for(need, gen, bleeding)` |
| `fp/kits` (nothing committed yet) | hook errors reported; `eco_signal`; `body.*`/`mind.*` entry clauses waived out of the world; `st.on` and `resume`; `lower_end` floored; knowledge decay; `growth.wear(...)`; `may_arc` for a planned launch; hoard in `needs`; `stale:hands:<skill>`, `stale:lexicon:<town>`; an empty place's lock |
| `fp/integ` 97c9df0 | exact hours for women who change places; heat as the mean of the beat for the settle's own makes; bounds at their clock time; a kind with `med_drift=True` moves her body itself |
| `fp/wp31r` 7f61f73 | `test_hollow_kind.py` (U-E flows, U-W words, U-C chores and `--self-test` still to come) |
| `fp/wp29` ff4ea88 | `tools/hollow_economy.py` with scenarios and targets |
| `fp/wp21b` 2e82ea1 | the 14 old kinds on the v2 framework |
