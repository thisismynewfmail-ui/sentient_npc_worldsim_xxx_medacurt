# WP15R3 - working notes (builder)
Worktree .claude/worktrees/fp-wp15r3, branch fp/wp15r3, base = factory 3756b6c (holds the merge of fp/wp15-r2).
Files: sentient/hollow/logistics.py, tests/test_hollow_logistics.py only (allow.txt).

## Checklist
- [x] confirm findings 1-4 on 3756b6c with the checker's probes (cf4, cf5, cf7, cf8)
- [x] 2: _mark counts only chests read in this pass + check (3df66fb)
- [x] 4: owed kept only for keys a take can owe + check (8a4b2f7)
- [ ] 1: checks for MC10, MC14, MC4, MC11
- [ ] 3: docstring, report, hand-off for the hoard-identity window
- [ ] mutations proved (mine + the older sets still red)
- [ ] acceptance: logistics, economy, econz, background, hollow (heavy), creative (heavy)
- [ ] owncheck, signatures, attribution, clean worktree
- [ ] report.md, doc_delta.md, builder_report.json

## Found on the way
- _unroute left a routed stone in the gems' mix: the hive's 2 rubies handed out as 4, two quartz gone (r3_unroute_mix,
  log 091557_32132).  One line, a check, its own commit.
- The hoard-identity double is dormant only on factory's tip: fp/integ's cantor.py:2358 takes bait in the hive's beat.
- A hook that only books AFTER the move does not close the held chest (r3_hook_variants, 085826_23302): it must also bring
  the chest up to date BEFORE the move.
- I ran the suite once directly instead of through hrun (the split of the first two commits) - say so in the report.
