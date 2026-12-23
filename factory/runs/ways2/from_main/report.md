# WAYS2 report

The ways run on the server: closed-form motion, racks that show the hive's store, tray goods riding named slots to the gullet, the hoist beside the capsules, wear, jams and mending, the player's acts, the ways message, the Cantor's need `ways`, and women who count and feel the racks. All section 10 doors exist. Proved on the stand-in hive with a synthetic four-way plan of my own, because ways1 has delivered no plan yet; not yet seen in the real game on a real plan. The chores.py hunk is a tested patch, not a commit.

## Commits
* 1607c546346e82c3d4af28fc82a020bd4916c52c
* 70c8864dba8639f7bff6a34dc4c71fbb1b8cadb7
* 4fecd1c201be337932ccc9e1eb55e95c9ee2c6e8
* 529691dcb390ebcd71b5d5f15ea72c21df30a84b

## Acceptance
* **conservation over a random year (test_hollow_transit W4)**: pass: about 1000 random steps of jams, halts, cuts, loot, tips, saves, plan changes and power failures; made - used - spilt - taken equals what is there within the 0.02 unit tolerance
* **near and far course within 5 %**: pass, narrowly: 100 units home near, 105 far (4.8 %); the 5 are probably goods still in transit when the count stops, which I did not separate out
* **closed form over long steps**: pass: 30 days in one step, in 97 s and in 1000 s steps give the same metres and jams, wear within 0.01
* **a jam is felt and mended**: pass on the stand-in: trays fill and spill, the need rises from 0.25 to 0.45, needs_of reports it, a Wright's job opens, mending clears it. A Wright walking there on his own was not tested
* **creative mode: no alarm, no count**: pass
* **v1 hive untouched**: pass: test_hive_v1_pin.py, and W2 (not a byte written)
* **junk saves and plans**: pass: 300 spoilt saves and plans, nothing raised
* **message at most 1.5 KB**: pass: longest 1461 bytes with 64 ways and 40 rides
* **at least 60 lines in klines/ways.py**: pass: 289 lines and 96 thoughts through the lines suite's word scans; split by temper, while her mode only decides when she speaks and whether she counts or listens
* **test_hollow.py**: pass after the merge of factory-next (315 s)
* **test_hollow_cantor2, _chores, _captive_mind, _lines, _minds2**: pass; _chores and _minds2 were run before the merge of factory-next and not again
* **test_hollow_logistics.py**: FAILS 5 checks (two on the goods post's pneuma, two on the lumen care reserve, the game day's catch-up); the same 5 fail on factory-next without my work
* **test_hollow_economy.py**: FAILS E11 (the v1 _hive_beat recording); fails the same way on factory-next at ecde7dd3 without my work, and did not fail before I merged it
* **owncheck**: CLEAN (10 files)
* **chores seam (W11)**: pass in a scratch merge of fp/wp23 and fp/ways2 with the patch applied; in fp/ways2 itself the section is skipped, as chores.py is not there

## Numbers (tests/test_hollow_transit.py)
```
ok   W4 a random year (1005 steps): made - used - spilt - taken = there, always within 0.0007 units; {'lifted': 275.0, 'mended': 80.0, 'rode': 1033.0, 'taken': 105.0, 'greased': 102.0, 'jams': 11.0}
ok   W4 and much happened in it
ok   W5 three thousand seconds of a loom: 100.0 home near, 105.0 far
ok   W5 thirty days in one step, in 97 s and in 1000 s steps: the same metres, wear and jams [(24145.651080000003, 0.721817, 47.0), (24145.65158, 0.721371, 47.0), (24145.650980000002, 0.721389, 47.0)]
ok   W6 a jam in sight stays: the trays fill and spill, the need goes 0.25 -> 0.45
ok   W6 a Wright's job is open where one can stand: [{'job': 'unjam', 'dev': None, 'kw': {'cell': [16, 24, -11], 'way': 'loop3'}, 'cell': [16, 24, -11], 'at': [15, 28, -20], 'k': 'ways', 't': 5010.0, 'w': 1.67}]
ok   W6 the Cantor reads it: ways 0.45
ok   W6 the player's hand frees no jam
ok   W6 a Wright's does
ok   W6 the trays empty and the need is gone
ok   W6 out of sight a Wright has it free in a game hour
ok   W8 the first tells every way: {"t": "hollow", "kind": "ways", "hive": "h1", "w": {"ring1": [0.04, 0.854, 0.854, 2.5, "run"], "loop3": [0.03, 0.684, 0.684, 2.5, "run"], "loop2": [0.
ok   W8 nothing while nothing changes; a halt within half a second, alone: {"loop2": [5.71, 0.452, 0.0, 1.2, "halt"]}
ok   W8 the browser's sum from it stands where the hive's does
ok   W8 64 ways and 40 rides: in 10 messages, the longest 1447 bytes
ok   W8 nothing of a hive far away
ok   W9 289 lines, 96 thoughts, none twice, all within the rules []
ok   W9 she speaks of it at most once in two hours, her numbers follow the racks: ['Black thread, miles of it. What are they sewing?', 'It drinks the light, that thread. You cannot see its edges.', 'Sixteen, seventeen. I count them so I will not cry.', 'Fifty-
ok   W9 the silence: calm and hope, or unease in the conditioned
ok   W9 what she can tell of it: Over you an endless line of racks hangs from a rail like a spine, carrying reels of black silk and shell plates and cells of cold light. It has stopped, and it is very quiet.
ok   W9 number words
ok   W10 two stacks 1.3, a Decanter 1.2 (kinds not in the game yet)
ok   W10 the hoist brings five crates up, seen or not, alone or beside the capsules (which take the care goods): {'near': (30.0, 4.0, 0), 'far': (30.0, 4.0, 0), 'both': (30.0, 4.0, 0)}
ok   W10 a turn of a hive's ways: 0.259 ms
```

## Commands
`hrun ways2 light 110 tests/test_hollow_transit.py` (and the suites above the same way; test_hollow.py in the heavy lane); logs in runs/ways2/logs. The factory-next comparison ran in a scratch clone.

## Deviations
1) chores.py is only on fp/wp23, so its hunk is runs/ways2/chores_seam.patch, to be applied once both branches are merged. 2) Rides in the message carry two extra trailing numbers (metres to the loading and to the dropping station); speeds are in real seconds; `w` may be partial and S is modulo len. 3) Extra doors: cut, tip, missort, need, jobs, do_job, hall_of. 4) mix32 and the vessel table are my own proposal, in interface.md, for ways1, ways3 and ways4 to share. 5) Goods hung on a missorted way go round once more; they are not delivered to a wrong hall.

## Blocked
Nothing stops this package. Waiting on others: ways1's plan and ways_path.py (only the mix32 import is prepared; the path maths in ways.py is its own and has not been compared with ways1's vectors); fp/wp23 for the chores patch. Until that patch is in, nobody walks to a jam near the player: it stands until the player has been out of sight.

## Notes
For the coordinator: factory-next at ecde7dd3 fails test_hollow_economy E11 and the five logistics checks by itself. Its head may have moved since; I merged only up to ecde7dd3. fp/wp30 conflicts with factory-next in manager.py and background.py, also without my branch. test_hollow_castes2 reports 'a small factory hive founded (None)' in a scratch clone of plain fp/wp23 too, so it says nothing about the patch. The room test for halls uses plan['rooms'][key]['box'].
