# WP-D1.2 lung - Choir Lung: checklist

Base: factory-next f43b66c (stubs not in yet at Dec 23 09:16). Early start: design and drafts under runs/d1-lung/draft until STUBS_READY.

- [x] coordinator notes, EARLY_START, plan sections, decisions, audit (F5), integration rows, my CONTROLS/ECONOMY/CLIENT/LAYOUT/selection sections
- [x] server code: kindspec, devices, panel, panel_text, panel_math (lung), economy (lines, sabotage), background, captive_mind, ambient
- [x] rest of the server code: social, alarm, alloc/cantor.note, captive_lines loader, hollowstand
- [x] client code: devices.js KIND v2, biomech, bmat, kinds_common, poses, standins, galleries
- [x] design.md
- [x] drafts: kspec, dev, klines, tests/kinds, kind js, pose js, doc
- [x] stubs in: fast-forward, lay drafts, commit
- [x] own checks green, generic suites green
- [x] model rendered, every picture read, review.md
- [x] live=True, acceptance through hrun
- [x] report.md, doc_delta.md, needs.md, builder_report.json, owncheck, clean worktree, StructuredOutput

## Log
- 09:56 UTC MISTAKE: worked in scratchpad/tree, taking it for mine; it is shared (d6-mimic, d2-somnarium). ~09:45 extracted factory-next over it and replaced tests/kinds; 09:53 overwrote sync.sh (mimic's name), laid lung drafts and lines in, then deleted sync.sh and try1.py. Restored by content: lung stubs, kinds_fold.js, poses_all.js, blocks.py. sync.sh NOT restorable. Reported to main. I use ONLY scratchpad/d1-lung-private from now on. Goes into report.md.
- design.md written; drafts: kspec, dev, klines (untested).
- 10:00 server drafts import; own checks (tests/kinds/lung.py) green at seeds 1-3; gate.py, captive_mind --no-world, lines, words, minds2 (but "no factory kind live yet" pin) green in my private tree; registry red only on its pins of the 14 v1 kinds. Next: far=near check, client model.

## FROM THE COORDINATOR (Dec 23, 10:39)
The handbook is now complete except 03 (runs/devkit/01, 02, 04, 05, 06). runs/devkit/LESSONS.md points 1, 2 and 42 were CORRECTED and 50-59 added: stocks and knowledge are put by the kind's own work(); a new tile has no st.on until the first stop, so test st.on !== false. Check your files against them before the final gate.

READ runs/d1-lung/from_coordinator.md (10:57 UTC): the per-kind runner is in, LESSONS 60-105, what to do before you report.

READ runs/d1-lung/from_coordinator.md points 5-8 (11:45 UTC) before you report.

# REPAIR ROUND 1 (after the FAIL verdict; from 12:00 UTC). Probes: runs/d1-lung/repair/
Findings S1..S8 (server), C1..C12 (client), L1..L4 (coordinator_look.md), F1 (LESSON 137/138: factory, in/out), LESSONS 110-139.
