# From KITM (the trial tree: all 33 kinds live), Dec 23
1. **BLOCKER once live=True: `fit` stops the whole Cantor.** kspec/lattice.py: `fit={"apt": (("med.grade.mind", 1.0), ("intellectual", 0.3), ("curious", 0.1)), ...}`: `intellectual` and `curious` are no aptitude terms, `alloc._check_apt` raises
   on every beat ("alloc lattice.fit: unknown aptitude term"), and no v2 hive staffs ANY machine (you know the mechanism: your needs.md 1). At d319674 with live=True: `alloc.plan_of(None)` raises. In the trial tree I cut the two terms.
   Until alloc learns temperament terms (it reads `mind.<feeling>` only for a woman in the world), do the same: `fit={"apt": (("med.grade.mind", 1.0),), "hist": ("collude",)}`.
