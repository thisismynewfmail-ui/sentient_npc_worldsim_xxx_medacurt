# WP-22 re-verification (round 2) - checklist
- [ ] read decisions, plan sections, designs (ECONOMY 5, integration), audit findings
- [ ] mechanical: signatures, attribution, owncheck, pyc, merge with factory
- [ ] read each repair commit in full
- [ ] rerun verifier probes run_all.sh on da99dbb and explain each BAD
- [ ] rerun repairer proofs (x_reissue, x_p8, mutate2)
- [ ] attack each of the 15 findings from another side
- [ ] acceptance suites via hrun wp22-rv2 (branch, merge with factory, base where failing)
- [ ] content boundaries (strings)
- [ ] reverdict.md / reverdict.json; remove worktree
