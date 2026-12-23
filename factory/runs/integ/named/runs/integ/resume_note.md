# integ: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **build** (state of 2026-12-23T12:35Z).
- Branch fp/integ: 90422b2b Cantor v2: the plan knows who was read and who was heard out; the seams between the packages get a suite. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/integ/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/integ/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- UNFINISHED EDITS were saved as /tmp/claude-0/s/700943689241/scratchpad/factory/runs/integ/uncommitted.patch (made on 90422b2bf): read it, then `git -C /home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-integ apply --3way /tmp/claude-0/s/700943689241/scratchpad/factory/runs/integ/uncommitted.patch` and keep what is right. One hunk may be a trial change it made to prove a test.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/integ/verify*/ and may be used, its judgement may not.

