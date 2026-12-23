# From the coordinator, Dec 23, 13:16 UTC (binding for the fix of wp13)

Your work list is runs/wp13/postverdict.json (4 findings). The re-verifier left tried patches: out/wp13-rv/r2/fix/ (1_junk_records, 2_handoff_whole, 3_tests_framework2, 4_registry_guard). Read each, judge it, take what is right; they are proposals, not orders.

- Finding 1 (junk in saved records) and finding 3 (looks at every place): yours, on fp/wp13-r2 from `factory`.
- Finding 2 (a tile without its places): the hand-off - `chunk.hdev_tile`, `devices.TILE_V2`, a tile written whole at its chunk's first arrival - is DONE on fp/kitc (runs/kitc/READY.md, "tiles carry"; runs/wp30/from_kitc.md says what holds). Do not touch sentient/world/chunk.py or TILE_V2. The wheel's mirrored seats are done on fp/wp18-r2 (08f028a3). Yours is only the optional last sentence: the no-walk branch of dev_basic.Dynamo.body_at on the blueprint's own cells, if it is right.
  Check once that your branch and fp/kitc merge into factory-next without a fight (git merge-tree --write-tree), and say in your report which of your checks read a tile WITHOUT `g` on purpose (they stay right on `factory` until kitc comes).
- Finding 4 (the guard that slipped to the wrong section): factory-next has it since 3da8272; take the same change onto your branch so that `factory` gets it too (identical text merges by itself).
- The re-verifier's notes (1)-(5) are routed already; (2) and (3) went to wp30/wp14r3. Do not work on them.
- This machine is very loaded today: light suites through `hrun wp13 light`, one heavy suite at a time, no repeated runs of the same thing. Time budgets that go red under load are no findings.
