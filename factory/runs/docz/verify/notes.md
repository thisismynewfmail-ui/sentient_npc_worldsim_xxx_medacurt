# DOCZ verifier notes (docz-v)
- owncheck CLEAN, 13/13 signed, attribution lines right, 4 files.
- registry suite: rc=1, only R-11 9.41 s (limit 1.5) and suite 21.57 s (limit 3) at load 41. Base run pending.
## Findings (running)
F1 (bug) docs/hollow.md ledger "Lines": says heat (and temper) read their target as the beat ends; economy.py lines_settle/_Window: heat is closed form within the window, target read again at every landing; econz delta said "the OTHER instantaneous lines (torque, rhythm, flow, nerve, calm)". Contradicts the page's own power bullet.
- words suite on fp/docz (hrun docz-v light): rc=0, 0 failures, 47.2 s; 4 stale allow entries (347, 349, 353, 355), 1 pending residue dev_berth.py:6.
- second worktree v-docz-base (detached at factory) created for base runs: REMOVE at the end.
- registry suite on BASE 3756b6c (timed lane): rc=1, the same two lines: R-11 8.35 s, suite 18.48 s. So pre-existing/wall clock, no regression.
