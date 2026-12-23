# needs.md - WP-29 (the balance harness): faults found in files of other packages, with the numbers

All on factory-next f43b66c (fp/wp29 changes no game file). Probes: factory/out/wp29/probe/.

## 1. An unwatched hive never staffs a wheel or a loom again after its founding -> every hive goes dark (alloc.py, WP-06/WP-22)
* What: `alloc._Need.gate_mask` reads a kind's entry on a woman out of the world with `body` None; a `body.*`/`mind.*` clause is then
  False whatever its op (the DSL's rule). The dynamo's and the loom's entries are `strain < .25, energy > .7`: nobody out of the world ever
  passes. The prefill's crew works until spent, then the wheels stand empty for good. (The Heart has its own way round: `heart_fit` waives
  the row's `world_paths` out of the world. WP-22's second verifier found the same as "A4".) Every new shift kind whose entry names
  `body.energy` (stepmill, galley, yoke, galvanic ...) will do the same.
* Numbers (`whatif_unseen.py 10 3 small,medium,large labor,harvest`: 10 days, seed 3; mean bank of decks 1/2/3, deck-hours dark of 720):

  | cell | as it is | the entry's body clauses waived out of the world |
  |---|---|---|
  | small labor | .21 .22 .32, 354 dark | .86 .95 .97, 0 dark |
  | small harvest | .22 .22 .33, 351 dark | .78 .86 .92, 0 dark |
  | medium labor | .17 .17 .23, 485 dark | .86 .87 .93, 0 dark |
  | medium harvest | .18 .17 .23, 484 dark | .97 .97 .98, 0 dark |
  | large labor | .17 .16 .21, 521 dark | .82 .77 .89, 0 dark |
  | large harvest | .17 .15 .20, 527 dark | .96 .96 .97, 0 dark |
* Reproduce with the tool: `tools/hollow_economy.py --size small --doctrine labor --days 3 --seed 3 --out <scratch>`: the page names it
  ("dynamo wanted with places free ... gh: energy > 0.7 (nobody sees her body out of the world) 100 %").
* Suggestion: as `heart_fit`: out of the world the row's `world_paths` clauses give way to an unseen reading of the same thing (her strain,
  no failing flag, the hours she has rested in a place that feeds and warms her), so that watched and unwatched hives staff alike (9.5).
