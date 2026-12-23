# Early start: your package was started before the stubs landed (binding)

WP-31's stubs (your seven files, the block, the items, the sigil, the aggregators' imports) are being written right now by another agent. The signal is the file
`/tmp/claude-0/s/700943689241/scratchpad/factory/runs/wp31s/STUBS_READY`; a little after it the coordinator merges that commit into `factory-next` (check:
`git -C /home/user/sentient_npc_worldsim_xxx_medacurt cat-file -e factory-next:sentient/hollow/dev_<key>.py`).

(On a helper machine of the build farm the file STUBS_READY may be missing: only the `cat-file` check counts; the machine's loop fast-forwards `factory-next` every four minutes.)

Until then:
1. Read: your plan section and wave, 2.0, decisions.md, the integration rows, your CONTROLS / CLIENT / ECONOMY / LAYOUT / selection sections, the handbook sections in `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/devkit/` as they
   appear, the v1 kinds nearest to yours (code and pictures).
2. Design: write `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/<your id>/design.md`: the machine as ONE organism (a sketch in words of its silhouette, spine, moving parts, what each part shows), the procedure as a
   chain of causes, every verb with its effect and its clue, the modes of her mind with three voices each, the emergent scenes you want players to find, the open questions
   with your answers.
3. Draft the seven files in `/tmp/claude-0/s/700943689241/scratchpad/factory/runs/<your id>/draft/` (same relative paths). Do NOT commit anything on your branch yet.

When the stubs are in `factory-next`: from your worktree `git merge --ff-only factory-next` (your branch has no commits yet, so this is a clean fast-forward), then lay your drafts
over the stubs: the stub's identity fields win (block id, label, deck, hall, slots, pose names, `st` keys, tier, module) unless your sections prove one wrong - then say so in needs.md.
From there commit early and often. Wait for the signal, if you must, with a background `until` loop or Monitor, never with foreground sleep.

## Lessons from the builders ahead of you
`runs/devkit/LESSONS.md` (when it exists) is the coordinator's running list of what the first wave's builders and verifiers found out: template faults and their agreed
work-rounds, fixes merged into `factory-next`, looks that worked. Read it before you lay your drafts over the stubs, and again before your final gate. What you find out
yourself that the other 32 should know goes into the first lines of your needs.md under "For everyone".
