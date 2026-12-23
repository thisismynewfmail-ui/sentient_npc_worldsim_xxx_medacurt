# Z6: the hand-over (coordinator, Dec 23, 12:20 UTC). Read this first, then notes.md, coordinator_notes.md, needs.md

The first builder worked on the main machine (load 52 on four cores) and was stopped at 12:14 at a clean point: branch `fp/z6` at **982cc57**, everything committed. You go on from there on machine 5, where `ways1` (the rails) is built too.
**What it did** is in notes.md (the ticked boxes) and in the commit messages; it measured `scratch/prof.py`, wrote the variants' table and all checks. Its own tools are in `runs/z6/tools/`: copy them to `out/z6/scratch/` (they expect that place, and a staged copy of the
tree at `out/z6/snap/<letter>`: snap.sh makes one; the last was `snap/i` = 982cc57) and go on with `final1.sh` (identity of variant 0, sketches of all sixteen, facts and sheets of the five changed variants 4, 5, 6, 8, 11).

**What is left** (notes.md, last boxes): the matrix for medium and large on the final code; read the small and large plans yourself; WALK_MORE from the printed ratios; the times; the regressions; world_var.py once; doc_delta.md with fresh numbers; report.md, builder_report.json; owncheck; merge factory-next.

## Decisions on needs.md
1. **Items 1, 2, 3, 5 (faults of the first plan that the variants do not have):** the first plan stays as it is, byte for byte, because the suites' pins stand on it; but **no hive a player can find gets it**: `variants.of(seed)` answers 0 only for the pinned seeds (1234, 77, 3 and whatever else the
   suites pin, listed in one tuple with the reason) and one of 1..15 for every other seed. Say so in the code and in doc_delta.md. If a suite founds hives on other seeds and pins coordinates of the first plan, add its seed to the tuple rather than editing the suite.
2. Item 4: agreed, nothing to do in the first plan.

## The rails (new, the owner's order of today; design/transport.md v1.1)
`fp/ways1` lays overhead rack rails through every hall and both rings (`sentient/hollow/hive2/ways.py`, `ways_path.py`; plan["ways"]). They must be free in **every variant**, size and doctrine. So:
* read `git show fp/ways1:sentient/hollow/hive2/ways.py` and tell its builder (write into `runs/ways1/from_z6.md`; it looks there) which names of yours it should use: the hall's own frame (`hive2/turn.py`), the variant's places, the mains' routes. A rail laid in the hall's frame turns with the hall.
* the merge order is: your branch first, then ways1 on top of it. Say in READY.md (create it) as soon as the generator itself will not change any more (that is probably now): the coordinator merges your code into factory-next at once, before your matrix is finished, so that ways1, the halls' team and the
  machines' tests stand on the final plans; what the matrix still finds comes as a second commit.
* what a variant would have to give up for the rails (a niche at rack height, a low arcade) is yours to change: 4.1 m free under a hall's rail loop (rail 5.5, load's underside 3.35), 0.5 m to each side.

## Dec 23, 23:50 UTC: GO ON (binding; the newest entry, it wins over what stands above)
a. FIRST finish or drop the unfinished edits in the worktree (uncommitted.patch, last_steps.md), then merge the newest factory-next into fp/z6 (git merge --no-edit factory-next: signed, never rebased or forced). It is now the owner's main plus all
   merged work (arsenal, androids). Block numbers moved: the 14 first machines 472-485, the factory's 33 kinds 563-595, the socket 596, new blocks only after it (ways0: 597-605): no number of your own anywhere.
b. `hollow.takeable` refuses whoever is not dressed: a stand-in needs an outfit (make_npc gives one). Suites that copy web/js take the folders weapons and android along. Never touch the owner's own Breeder files.
c. F/design/dark.md is binding: content rules v2, the register, speed. Open findings whose ONLY ground was the old "no gore, no lasting harm, no skulls": strike them. All others stand, above all the seven rules of its section 2.
   The 33 farm machines keep their vital floor and their safe verbs.
d. Only findings of kind bug or boundary are repaired now; minors go into runs/z6/later.md, one line each.
e. Test runs that the pauses cut off are no results: run them again.
f. Read runs/z6/from_main/ too (the coordinator's newer copies: coordinator_look.md and others, where they exist).
