# WP15R3 - Logistics v2, the third post-merge fix (builder) - WORKING VERSION, results still being filled in

Branch `fp/wp15r3` in `.claude/worktrees/fp-wp15r3`, base = `factory` 3756b6c (the merge of fp/wp15-r2). Files:
`sentient/hollow/logistics.py`, `tests/test_hollow_logistics.py`. Probes and scratch trees: `out/wp15r3/`; logs:
`runs/wp15r3/logs/`.

## State
- 3df66fb finding 2 (marks only the chests read) - committed, signed
- 8a4b2f7 finding 4 (owed only for what a take can owe) - committed, signed
- finding 1's checks (MC4, MC10, MC11, MC14) - written, green in the full suite (log 091748_7804), being committed
- a routed stone left in the mix (found on the way, 2 rubies -> 4) - fixed with a check, to be committed on its own
- finding 3 (docstrings, sec_identity) - written, to be committed
- still to run: the mutations, the older mutation lists, the fuzz, the acceptance suites, a timed logistics run
