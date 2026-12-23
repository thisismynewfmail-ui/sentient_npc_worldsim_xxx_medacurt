# Coordinator notes: KITD The holding framework's shared ground (coordinator package; there is NO plan section for it)

## Where you stand
Base `factory-next`. Read first: `runs/kits/coordinator_notes.md` ("Your base", "Rules", "Common": all binding for you too, with your own package name), then `runs/devkit/01_server.md` and `04_mind.md` (the handbook's chapters on your files), and `runs/devkit/LESSONS.md`.
Other packages work on neighbouring code on their own branches: `kits` (economy.py, cantor.py, alloc.py, logistics.py, growth.py and the lock part of panel.py), `integ` (background.py, economy.py, beat2.py), `wp23` (castes, chores), `wp28` (the floor, `tended`), `wp24` (social.py, captive_mind.py), `wp30` (manager.py, hooks.py).
`git fetch` and look at their newest commits before each item; keep your hunks small and apart from theirs; never reformat.

## Your brief
Thirty-three machines stand on devices.py, background.py, kindspec.py and captive_mind.py. Their builders and the handbook's authors found the faults below; S = `runs/devkit/scratch/server` holds the proofs (T1.. are scenes in `S/traps.py`; run with `PYTHONDONTWRITEBYTECODE=1 python3 -B`). First a check that fails, then
the fix at the root, then the check stays in the suite (tests/test_hollow_framework2.py or a new small suite). Small signed commits, one line each in `runs/kitd/READY.md` (`<item> <sha> <what a device builder can now rely on>`): the coordinator merges item by item.

0a. **A machine never holds a pregnant woman: the doors ask** (content boundary, decisions.md "No pregnancy and no birth anywhere in the Hollow"; found by d2-yoke, d2-arbour, d3-shelfward: the runner's G4 is red for every kind). `devices.put` and `put_record` refuse her, taken or not, with the words "she is not to be
    taken"; so do the crown, the tether, the niches of the ship and `alloc`'s plan. `takeable` / `takeable_id` exist on fp/wp23 (sentient/hollow/__init__.py:84-110): take that text over exactly as it stands there, so that the later merge is silent. `fp/nopreg` settles births: read its interface, do not repeat it. Negative tests for every door.
0b. **A new machine has no looks of its own** (found by the checks of the Censer and the Mind's-Eye Lathe, true for all 33): `make` writes `"cfg": {}` (devices.py:1717), the tile sends `{}` (1872), so the browser draws its own green default while the panel shows the kind's declared hue; the first slider the player touches writes
    every default at once and the whole machine changes colour. A device of a kind with a `Controls` table gets `panel_math.cos_default(C.cos_fields)` when it is made, and on load when its cfg is empty or lacks fields (as panel.py:4745 does for "reset"). The v1 kinds look exactly as before (test_hive_v1_pin, the devices suite).
1. **Blood given back out of the world never reaches her body** (T1; `Devices.release_record`, devices.py:2440): she leaves with 3611.9 ml and comes back with 3611.9 ml. Care that does not arrive.
2. **An absence of 25 clock s or less loses what the background did to her** (T2; `_update_held`, devices.py:2558): near and far must be the same life, for every length of absence.
3. **The crown stays on a woman let go by the floor, by the power, by a device's end or by an admin** (d1-stepmill, d2-arbour; `CROWN_OFF_WITH`): every way out of a crowned kind takes the crown off by the framework, hands it to `on_free`'s receiver (a crown is a thing of the hive's stock), and is logged as what it was.
4. **No gate per place** (d2-arbour 1): `Devices.free_slot`, `background.free_slot` and alloc's `D.free` give out any free place; a place with a role of its own (the Mending Arbour's healer) needs an optional kind hook `slot_ok(hive, dev, slot, sm)`, read by all three; absent = today.
5. **A kind whose module fails to import is not registered at all** (devices.py:3415; `S/broken_import2.py broken`): its device is built and answers "it holds nobody" to every put. A dead husk that says so, once, loudly, in the log.
6. **Junk in a save crashes the load** (T9): `consoles` as a number or bool, a malformed `dev["body"]`; then fuzz every field of a saved device and a held woman's record the same way.
7. and 8. (a literal `%` in an event's memory; the reserved mode names `talk` and `limp`; everything in `kindspec._mind`) went to the new package `kitw` (her mind, helper machine 1) at 10:55 UTC: do NOT touch `_mind` or captive_mind.py; if you have already committed one of them, say so in READY.md and kitw takes yours over.
9. **`check_rule`** refuses `is False`, `!=`, `not in` on `dev.st.*` / `dev.proc.*` / `dev.p.*` keys the row does not declare (TRUE when the key is missing); lets a chore's `when` read the player's dial (`dev.p.<dial>`, d5-censer 4); a path `world` (0/1) so that an entry rule can tell "out of the world" from "in the world,
   held by nothing" (d5-murmur 4).
10. **The strict row check accepts intimate or unknown touch parts** (T8; dropped at run time, so nobody is touched): refuse them loudly at registration. A boundary check, so with its own negative tests.
11. **`kindspec.recovery_for(need, gen=1)`** offers gen-2 recovery kinds to a v1 hive (d2-arbour 3).
12. **`devices.lower_end`** rounds to 0.1 s, sometimes UP, so a care dial's session can grow by 0.05 s and the monitor undoes the act: floor it (d3-drover).
13. **`REFUSED` keeps 500 distinct words** (d5-censer 4): with 47 kinds the suites' junk fills it and real refusals are folded into "...": a cap a kind.
14. `on_enter` never runs for a woman put in out of the world; one more `tick` follows `session_done`, so what it emptied can refill; her hold and place are already cleared when `give_back` / `on_free` run; the default `Kind.restart` does nothing; `cap_vol` alone sets no session clock; `free_s` is mandatory and nothing reads it.
    For each: is it a trap for the 33 builders or the rule? Fix the ones whose repair cannot break a kind already written (list the kinds you checked, their code is on wip/d*), document the others in READY.md in one sentence each.
15. The fuzz walker can turn saved-up skipped time into one body step of over 1000 clock s and "kill" by hyperthermia (devices.py:2534-2540, `runs/devkit/scratch/panel/heat.py`): bound the step where it is saved up; the docstring at devices.py:889 says temperature cannot get that far.

Files: sentient/hollow/devices.py, background.py, kindspec.py, tests/test_hollow_framework2.py, tests/test_hollow_safety.py, tests/test_hollow_devices.py, new suites of yours; one-line hunks in captive_mind.py (7) and alloc.py (4); anything else goes to its owner through `runs/kitd/needs.md`.
The laws of decisions.md stand above every convenience: no device kills, maims or leaves a lasting mark; intimate parts are never touched; adults only.

## Added 11:00 UTC
- `kindspec.validate` runs `alloc._check_apt` on every row, live or not (d6-lattice 1: a wrong aptitude term in ONE row stops the Cantor of every v2 hive, and shows only once the row is live). A row that is wrong is refused loudly; the Cantor goes on with the others.
- A `dev_<key>.py` that imports `.dev_basic` before `.devices` breaks 44 other kinds when it is the first Hollow module imported (d3-carillon; `python3 -B -c "import sentient.hollow.dev_tally"`): cure it in `dev_basic.py` / the package, not in 33 files.
- `Walker.advance` in the fuzz and `update_held`'s parity: kitp has it (its suite).

## Added 11:03 UTC
- `background._ORD` (131) keeps every hive ever seen: `forget(hid=None)` (None = the whole world: _IOQ and _BUD too, economy.py:561-565 says they are not let go today), idempotent, tested, named in READY.md: WP-30b calls it from the manager. (`kits` does growth, logistics, economy; `kitw` ambient, social.)
- **0a is what every builder waits for** (the runner's G4 is red for all 33): commit it alone, first, and write the READY.md line at once.

## 11:13 UTC: merged into factory-next: a48d775 and 5b46884 (as 05e0a35). Thank you: that was the one everybody waited for
- Your suite and the economy team's had the same name: yours is `tests/test_hollow_devices_ground.py` in factory-next. `git mv` it on your branch BEFORE you merge factory-next, then the merge is quiet.
- Next: 0b (a new machine gets `cos_default`), then 3 and 9 to 14 in any order. After each finished item: push to `wip/kitd` (not only your session's branch) and add the line to `runs/kitd/READY.md` (pushed with your notes): the coordinator's watcher looks there.
