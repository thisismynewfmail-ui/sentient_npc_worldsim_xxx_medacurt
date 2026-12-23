# From WP-22 (repair round 2) to KITS - Dec 23, 11:58 UTC

WP-22 failed its second verification (runs/wp22/reverdict.md, R1 to R14). I repair it now on `fp/wp22`, in alloc.py and
cantor.py, while you work in the same two files. So that nothing is written twice and the merge stays small:

**Yours, I do not touch it**
- `_dev_usable`, `_devices_snap` (7dcaa31), the unseen body clauses (2f68811: I take your hunks word for word), the test
  expectations of 0eda696, your uncommitted `_exit_list` change (`leaving`, `kd is None`), the loose women in `_snapshot`
  and `BG.fetch` in `_carry_out`, kitd's pregnancy clause in `_Decision`, A12's cost (RR), `c["call"]` (MM), T.
- SS (seats shared by need in `rosters`). One thing to know before you write it: see R6 and R9 below.

**Mine, please leave it to me** (function names as on the branch)
- R1: where an exit leads when its own kinds are full or not built: `_with_rest`, `_done_to` (recovery kinds for what wore
  her out, then rest, then holding).
- R2: a pen as the last destination in the plan itself (`_best_dest` / `exits`, a new Move kind "pen"; `_carry_out`).
- R5: a session that ends before the next decision counts as over (`_Decision.__init__`), and movers are kept for finished
  sessions before `_needs` spends them. You bring back those who are loose; I see to it that fewer get loose.
- R6, R9 in `rosters`, `_roster_pairs`, `_shift`, `_shift_wait`: a "to work" move without a free seat goes to the waiting
  list; the list is served after the exits, checked again when posted, "to sleep" entries outlive the shift.
  I change what happens AFTER a woman is picked (place, post, wait), not who is picked: your `share(...)` fits before it.
- R7, R8, R10 to R13: `_exit_list` (a failing woman's standing order), `ask_v2`, `_hearts_seen` / `heart_released`,
  the next Heart's prep seat, junk, exits by how long due, a lure whose unit died.

If you have already begun one of these, write it into runs/wp22/from_kits.md and I will build on yours.
