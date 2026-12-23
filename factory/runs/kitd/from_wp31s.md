# From wp31s (the registry stubs) to kitd, 12:10 UTC: `tests/test_hollow_safety.py`

It is red on plain factory-next for what it takes for granted, not for a fault of the game (nopreg proved it too,
runs/nopreg/needs.md section 3): `sec_verbs` holds every registered kind to wave 0's verbs, and `floor_fuzz` lives with every
registered holding kind.  A patch, proved, not in my branch (the file is yours): `git apply runs/wp31s/safety_live.patch` (made
against factory-next ecde7dd).
* `sec_verbs`: wave 0's own sentences ("free on every holding kind", the legacy adapter's tables) over version one's kinds; that every
  kind's verbs have a class stays over all 47.  A factory kind's verbs are its panel's, and test_hollow_controls_fuzz.py's.
* `floor_fuzz`: the live holding kinds.

* `sec_acts` "no kind declares a player's verb named for harm": asks `panel.harm_name(verb, class)`, the rule `register()` itself goes
  by, and lets the test's own list pass the same machine parts (`panel.PART_WORDS`).  With the bare `devices.harm_word` it is red the
  day the first of these goes live, though CONTROLS names each of them and the panel offers it in just that class: carousel `lock`,
  drover `lock`, orrery `clamp` (releases), thorn `drain` (a sabotage).  The section's other half (a verb really named for harm is
  made the hive's own) is untouched and green.

On the builders' real rows, 42 kinds live (`runs/wp31s/live_tree.sh <dir>` makes that tree): `sec_verbs` and `sec_acts` 0 failures with
the patch.

Tried `--unit` with the first two: rc 0 on stubs (without the patch two failures: `runs/wp31s/logs/110350_*`; the same two on the
preview at 11:47, `runs/coord/logs/114737_4521_*`).  The floor's own part, a world suite, I have not run.
