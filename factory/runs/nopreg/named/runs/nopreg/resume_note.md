# nopreg: you go on where another agent was stopped

It was stopped from outside (a pause of the whole build or a lost machine), not for a fault, in the stage **verify** (state of 2026-12-23T13:19Z).
- Branch fp/nopreg: 6aea4703 Merge factory-next (90af7d5: the safety suite over live kinds, the Tally and the Carillon) into fp/nopreg. Everything committed there is its work: keep it, do nothing twice.
- Its last steps: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/nopreg/last_steps.md (read them first: they end in the middle of something).
- Finished stages have their reports in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/nopreg/ (builder_report.json, verdict*.json, repair*_report.json, reverdict.json) and its own notes (notes.md, report.md, READY.md, interface.md, needs.md) where they exist.
- It left no uncommitted edits.
- Edits in trees that are no package's own (trial trees, scratch copies) were saved too; whose they are is not always known. Yours only if the tree's name or your notes say so: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/art-h1.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/art-h2.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/art-h3.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/d2-orchard-scratch.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/devkit-client.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/off_head.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/econz/other_trees/wf_3c0f16bc-054-1.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/other_trees/wp13r_merge.patch, /tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp13/other_trees/wp13r_mx.patch
- Notes for this package from others and from the coordinator: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/nopreg/needs_routed.md, from_*.md, coordinator_look.md, and on a helper machine the newer copies in /tmp/claude-0/s/700943689241/scratchpad/factory/runs/nopreg/from_main/. Read them now and again before your report.
- factory-next may have moved since: `git merge factory-next` into the branch before you test, if your brief builds on it.
- If your stage is a verification, start it afresh: the stopped verifier's probes are in runs/nopreg/verify*/ and may be used, its judgement may not.


- Dec 23, 23:50 UTC: the machine coordinator has merged factory-next (be88ae38) into fp/nopreg (head e75ff6d9; the only conflicts were in the text of docs/hollow.md, for wp31s). Judge the package on this head; the merge commit itself is not its builder's work, but a fault it caused is a finding.
