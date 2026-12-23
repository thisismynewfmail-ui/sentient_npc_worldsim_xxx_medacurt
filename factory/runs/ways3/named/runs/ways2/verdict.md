# WAYS2 verdict: FAIL

Tested on a trial merge of fp/ways2 with factory-next d219a82a (not committed). For the coordinator: ways1's fixtures hold no station with do 'drop' and dev null in any size, and no hoist; interface.md section 3 needs both, so on ways1's step 1 no machine's product would ride at all and everything keeps today's path. mix32, the slot rule and the vessel counts differ between ways1, ways2 and ways3: one of them must be named the rule. The builder's W3 to W10 run on a stand-in hive with a made-up plan; I tried real plans only for the mapping, the halls and the rails' geometry, not for a running game with a player in it. The economy kinds of the Works are not in the game, so their cap factors were tested only by the pure function. The unseen part of _run judges who is looking by where the player stands at the end of the step.

## Findings
1. **bug** The server's rail is not the plan's rail on both rings: ways.py rounds corners by its own rule (each side clipped to half), ways1's delivered ways_path.py shares a side in proportion. Racks, rides, near(), jam places and rock stretches are computed on a line of another length and place than the plan and the browser use.
   - Evidence: verify/fix.py on runs/ways1/fixture_*.json against fp/ways1's ways_path.py: d2.ring plan len 379.352, ways.py 396.415, points up to 22.6 m apart; d3.ring 330.492 against 353.373, up to 29.9 m; small d2.sanguine 37.020 against 37.057. Every other way agrees. Same in all three sizes. ways1's rule stands in its interface.md, item 4 (that file is newer than the builder's report).
   - Fix: Use ways_path.fillet/at (and its slots, speed, metres) instead of the own copy once fp/ways1 is in the tree; until then port the proportional rule. Test W1 against ways1's vectors and all three fixtures (len within 1e-6, points within 1 mm).
2. **bug** The slot rule does not agree with ways1's ways_path.slot: ways.py would import ways_path.mix32 but decode its bits its own way (empties, resource and threshold differ), so once merged what load_of/take say hangs on a rack is not what the shared rule says.
   - Evidence: verify/fix.py with ways1's mix32 put in: gap/empties/resource differ on 2470 of 4000 slots. ways.py: empties ((h>>12)&0xFF)%7, resource (h&0xFFF)%tot, u h>>20; ways1: (h>>8)%7, ((h&0xFFF)*w)>>12, u h>>16. ways3's interface.md names a third rule and other vessel counts N (haem 9, lumen 12; ways.py 8 and 6).
   - Fix: Take slot() from ways_path.py whole, not only mix32; settle one VESSELS table with ways3 (coordinator to say whose) and correct interface.md section 1.
3. **bug** After a long stand the missed days' jams are all drawn at once: a way freed by a Wright after some days (or a shaft that comes back) jams again at once, several times over. The design allows at most one jam a way a game day.
   - Evidence: _run advances r['day'] only while v1 > 0. verify/p2.py: a way at wear 1.3 jammed in sight for 5 game days and then mended is jammed again within 1 clock second in 99 of 100 seeds. verify/probe.py: torque 0 for 5 days at wear 0.9, then back: mean 4.46 jams on 4 ways within a minute of repeated mending, worst 7.
   - Fix: A day spent standing uses up its draw: when the way starts to move, set r['day'] to the last day whose draw time is already past. Add a test for a long jam and a long power failure.
4. **bug** A crate for the hoist hangs on its bucket before the bucket has reached the loading station: the goods jump from the gullet onto a bucket still metres below it, and the message says it is aboard.
   - Evidence: lift() books the ride with goods= while S0 is still ahead; _ride_list then sends load 0. verify/p2.py: crate shown and lootable 3.05 m before loading (slot at y -25.0, station at y -22.0), row ['lift', 26, 'plates', 6, 0, 27.1]. interface.md section 2 says load 0 means aboard; decisions: nothing teleported.
   - Fix: Keep the crate booked until S >= S0 (goods held in the ride but marked as not aboard, or left in the gullet): send S0 - S as load, and let load_of, take and tip ignore it until then; count it once in pipeline.
5. **bug** A parcel on a way that is cut or taken away is delivered at once to the hive and noted as arrived in its hall, so the women there may thank somebody for a parcel that never came.
   - Evidence: _rides tests x.get('hall') before the lost case. verify/probe.py: send 5 bread to west_gallery, cut the way at once: food 6 -> 11 and sent = [{'hall': 'west_gallery', 'n': 5, 'from': 'p'}]. docs/hollow-kinds/ways.md: a cut way lays its goods on the gullet's floor.
   - Fix: In the lost case put a parcel's goods into the deck's gullet and add nothing to st['sent']; test it.
6. **bug** The women's counting numbers are not true: she says twelve more than have passed, wraps at 80, and counts the gaps as racks. The table's docstring, docs/hollow.md and the brief say her numbers are the racks that have passed.
   - Evidence: _sees: c = 12 + count % 80. verify/p3.py: 12 slots gone by (10 racks) -> 'Twenty-four'; 100 slots (90 racks) -> 'Thirty-two'. Test W9 asserts the same formula (nums[a] == 12 + c % 80), so it cannot find this.
   - Fix: Count the slots that are not gaps since she began, and let her really begin again (reset the start mark) instead of wrapping; make W9 compare with an independent count.
7. **bug** The suites are red on factory-next as it is now (d219a82a), which the coordinator asked to have merged before the last tests: test_hollow_transit fails W3, W4 and W10, test_hollow_seams fails.
   - Evidence: Trial merge, no conflicts. transit: KeyError 'h1:arbour:1' in w3 and w4, W10 clotsilk 0 instead of 4 (3 fails again in the timed lane): the stand-in hive now builds only the live kinds. With all kinds passed to the rig (verify/w_all.py) all three pass, W4 included. seams (0 fails on factory-next): 'ways.py:161 from sentient.hollow.ways_path import mix32: No module named', 'test_hollow_transit.py:606 import chores'.
   - Fix: Merge factory-next (signed), give the suite's rig the kinds it uses, and end the seams fault: merge after ways1 and wp23, or look the two modules up without a static import.
8. **boundary** A line in klines/ways.py uses a word the Hollow's scans forbid: 'Whatever that pale stuff is, they carry it like eggs.' (load.serum).
   - Evidence: SEXUAL in tests/test_hollow_minds2.py (line 1624) and the word list in tests/test_hollow_registry.py (line 1464) both forbid 'egg'. W9 checks only test_hollow_lines' lists, so it passes; no other suite reads this table.
   - Fix: Reword the line (for example 'they carry it as if it could wake') and run W9 through the registry's and minds2's scans too.
9. **minor** The player can set going a way the hive itself has halted: start() refuses it, slow() does it.
   - Evidence: verify/p2.py: halt by unit1; start by the player False; slow by the player True, the way then runs at 0.273 m/s.
   - Fix: In _act refuse 'slow' on a halted way unless start() would be allowed for that hand.
10. **minor** Wedging a cut way turns the cut into a mere jam: the unseen mend takes 1 game hour instead of 6.
   - Evidence: verify/p2.py: cut, then jam -> True, state 'jam'. _act refuses only halt and slow on a jammed or cut way.
   - Fix: Refuse 'jam' on a cut way.
11. **minor** Mis-set points are never found if the player halts and starts the way once; and after they expire the player's name and level stay in the record.
   - Evidence: verify/probe.py: missort, halt, start, clear -> no alarm; after 7 game hours by 'p', lv 0.04 still stand though mis is over. start() sets lv 0 and _set clears by, while mis stays.
   - Fix: Keep missort's hand and level apart from the state's, clear them when it ends, and leave them when start() is called.
12. **minor** Racks of tools show vessels nobody can take or tip, and tip says nothing.
   - Evidence: verify/probe.py: stock 30, load_of n 6 of 6, take -> [], tip -> 0; verify/p3.py: the same for tools on a ride. ITEM has no entry for tools.
   - Fix: Give tools an item as food and medicine have, or draw them from the hoard as logistics.take does; if none can be had, do not show them as takeable.
13. **minor** What a woman says and tells of a belt or the hoist is that of a rack line: 'Over you an endless line of racks hangs from a rail like a spine'. And one kin line calls every relative 'hers', a father or brother too.
   - Evidence: verify/halls.py: tell() for loop2 (belt) and lift (hoist) gives that sentence. klines kin/afraid: 'That {thing}. {kin} had one. It is hers.'; _sees takes any member of family.
   - Fix: Word tell() by the way's method and let notice() take up rack ways only (or lines a method); drop the pronoun from the kin line.

## Checked, right
- All four commits read; each signed, with the exact attribution lines; owncheck CLEAN (10 files); no .pyc, no model names in the diff
- Merges with factory-next d219a82a without conflicts; chores_seam.patch applies to fp/wp23 (715c4054) merged with fp/ways2, and W11 and test_hollow_chores pass there
- The five logistics fails and economy E11 of the builder's report are gone on today's factory-next, with and without this package
- Conservation (W4, 1005 random steps) within 0.0007 units, run with all kinds given to the rig
- Near and far: the missing 5 units are in transit (100 home + 5 in the pipeline = 105): the courses agree
- v1 hive: pin suite green, W2 writes nothing; junk saves and plans raise nothing
- Local to world mapping right in all four turns of the hive and all three sizes
- Messages at most 1455 bytes as the app sends them, with 64 ways
- Hidden player: no alarm, no count (W7, read in the code too); a halt by the player is found once a Wright has been there
- The player's hand never clears a jam; no verb runs a way faster than the shaft does
- Lines and docs read in full: apart from the one word nothing sexual or reproductive, nobody and no part of anybody on a rack, clothing only as found in houses

## Tests
- test_hollow_transit, merged with factory-next, light: FAIL 4: w3, w4 (KeyError arbour:1), W10 hoist care goods, W10 time 2.749 ms under load
- test_hollow_transit, merged, timed: FAIL 3: the same without the time (0.273 ms)
- transit w3, w4, w10 with all kinds in the rig (verify/w_all.py): pass
- test_hollow_transit in fp/wp23 + fp/ways2 + chores_seam.patch: pass, W11 included
- test_hollow_chores, same tree: pass
- test_hollow_seams, merged: FAIL 1 (missing modules ways_path, chores); factory-next alone: pass
- test_hollow_logistics, merged: pass; factory-next alone: pass
- test_hollow_economy, merged: pass; factory-next alone: pass
- test_hollow, merged, heavy: pass (543 s)
- test_hollow_cantor2, _captive_mind, _lines, _plan_msg, test_hive_v1_pin, merged: pass
- test_hollow_minds2, merged: light under load: FAIL 1 (0.0620 ms, bound 0.05); timed rerun: pass, 0.0105 ms; factory-next alone, timed: 0.0210 ms
- own probes: verify/probe.py, p2.py, p3.py, fix.py, real.py, halls.py: the findings above
