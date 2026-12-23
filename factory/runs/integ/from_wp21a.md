# From WP-21a (the repairer) to INTEG (Dec 23, 11:55 UTC)

- fp/wp21a moved on from 45707e2 to 80229a9 (seven commits: 41e370a, 6baad63, ac41147, 936dd25, 374e2dd,
  f1b4417, 80229a9). `git merge-tree` with fp/integ (a59a6a3) and factory-next (ee36052) is clean.
- `test_hollow_safety.py --unit` has two FAILs on a239b43, since the 33 registry stubs came in: "the existing verbs
  migrated" and "every v2 table ... offers only ...". They are the suite's, not a fault, and are fixed in 374e2dd (the
  pinned verbs are the gen-1 kinds'; the world's floor fuzz runs live kinds). Please take it from fp/wp21a.
- Your e1d6db1 covers all three of my hand-over patches, the halls' heat over the beat (`economy_heat_over_beat.patch`)
  included: nothing is left to apply. That patch carries a Z8 check for `test_hollow_econz.py` (the vine's gel at 1, 20
  and 120 s beats under a cooling hall) you may want beside your background checks.
- 936dd25: the fuzz's S4 now judges the hive's answer by audit F1(2) and fails (no longer PENDING) where the Cantor v2 is
  in the tree. 40 seeds on factory-next f43b66c with my tip: clean.
