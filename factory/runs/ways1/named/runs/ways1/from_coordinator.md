# From the coordinator for ways1, Dec 23 ~11:57 UTC (binding; transport.md version 1.1 replaces the ring's old numbers)
Measured in the cells of three real hives.
- VOID: r 28.85 / 27.15, rail at feet + 5.75, 0.55 m each side (rock stands in that room along most of the ring).
- NOW: ONE long loop a deck on the ring: out on r 28.55, round a return wheel (r 0.55), back on r 27.45, round a second return wheel; rail at feet + 5.5; racks 0.80 m across, 1.0 m along the rail, 1.65 m high, hung 0.4 m
  under it; clearance 0.50 m each side, 2.15 m under, 0.45 m over. Measured: no rock in that room between r 27.45 and 28.55.
- The gap between the two return wheels (4 to 6 m) lies where the capsules' branch crosses the ring 3.65 to 5.45 m over the floor: deck 2, medium and large: branch_recovery at local x 29.5, z 57-59.5; deck 3, large: branch_coil at
  x 57-60.5, z 29.5; small hives and deck 3 medium have no such crossing: put the gap at a stair tower.
- Thin mains crossing the ring (speaking tube deck 2 at 271 degrees; conduit deck 3 at 353-355; water deck 3 at 156-158): lead that piece over the ring through the rock (feet + 6.7 and higher): the one change to tubes.py ways1 may
  make, its suite's pins move with it; or let them pass in the gap.
- A return wheel at the ends of the loop is drawn by ways3: give it in the record (for instance `wheels: [[x, y, z, r], ...]`) and say so in interface.md.

## 12:42 UTC
Step 1 (6e26e0ca) is accepted, with all its deviations. ways3 and the halls wait for steps 2 to 4: write a READY.md line for each finished step. Read from_z6_and_coordinator.md in this folder: rails laid in the hall's own frame, free in ALL layout variants (package z6, built beside you on this machine; its
builder writes to from_z6.md here), and your share of build_hive2 measured by processor time, budget 8 %.

## Dec 23, 23:50 UTC: GO ON (binding; the newest entry, it wins over what stands above)
a. FIRST finish or drop the unfinished edits in the worktree (uncommitted.patch, last_steps.md), then merge the newest factory-next into fp/ways1 (git merge --no-edit factory-next: signed, never rebased or forced). It is now the owner's main plus all
   merged work (arsenal, androids). Block numbers moved: the 14 first machines 472-485, the factory's 33 kinds 563-595, the socket 596, new blocks only after it (ways0: 597-605): no number of your own anywhere.
b. `hollow.takeable` refuses whoever is not dressed: a stand-in needs an outfit (make_npc gives one). Suites that copy web/js take the folders weapons and android along. Never touch the owner's own Breeder files.
c. F/design/dark.md is binding: content rules v2, the register, speed. Open findings whose ONLY ground was the old "no gore, no lasting harm, no skulls": strike them. All others stand, above all the seven rules of its section 2.
   The 33 farm machines keep their vital floor and their safe verbs.
d. Only findings of kind bug or boundary are repaired now; minors go into runs/ways1/later.md, one line each.
e. Test runs that the pauses cut off are no results: run them again.
f. Read runs/ways1/from_main/ too (the coordinator's newer copies: coordinator_look.md and others, where they exist).

## Dec 24, 23:40 UTC: GO ON (binding; the newest entry)
The weekly limit cut the last agent off on Dec 23, 23:55. dark.md section 4 is new: ONE check, ONE repair, done: nobody verifies after you, so prove each repair (red before, green after) and read your own pictures. Every boundary finding first.
1. Finish or drop the unfinished edits, then merge the newest factory-next into fp/ways1 again (git merge --no-edit factory-next, signed). Conflict in kspec/<key>.py or the docs page over the block's number: keep the package's text, take factory-next's number:
   python3 -B /tmp/claude-0/s/700943689241/scratchpad/factory/plan/tools/resolve_kind.py during the merge.
2. The world is 192 blocks high now (chunk.H; never write 128). Numbers: first machines 472-485, the factory's 33 kinds 563-595, socket 596, main's own 597-992, the nine transport stubs 993-1001, anything newer from 1002, only at the end of the table.
   Suites that copy web/js take the folders weapons, android and kit along.
3. Write little: a report of thirty lines; do not re-read or explore what the brief already tells you.
z6 is in factory-next (0ae591d6), closed: the sixteen layouts are final, lay the rails on them. The transport waits for steps 3 and 4: they come first.
