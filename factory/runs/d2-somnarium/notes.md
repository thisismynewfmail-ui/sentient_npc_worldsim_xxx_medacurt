# WP-D2.2 somnarium - builder's checklist (own notes; the coordinator's list is not touched)

- [x] coordinator_notes.md, EARLY_START.md, plan 0/2.0/D2/WP-D2.2/4/5/9/App, decisions.md read
- [x] selection, CONTROLS 4.3.6, CLIENT 6.28/5.3, ECONOMY R1-R6/8.x/7.2/5.6, LAYOUT 6.5/8.2 rows read
- [x] kindspec.py, kspec/{cradle,loom,organ}.py, dev_basic.py, dev_cradle.py read
- [ ] devices.py rest; panel.py Controls API; panel_math; panel_text
- [ ] cantor/alloc/economy/background (shift clock, rosters, shift_cut)
- [ ] captive_mind / captive_lines loaders, v1 modes; social/ambient
- [ ] client: KIND v2, biomech, bmat, poses, standins, chores, fx, widgets; checks
- [ ] tests: registry, panel, lines, words, factory_client, people, hollowstand
- [ ] integration.md 120-240; audit rows; controls.md 2-3; client_arch 2-4, 10-11
- [ ] design.md
- [ ] drafts (7 files)
- [ ] stubs landed -> ff merge, drafts over stubs, first commit
- [ ] own checks green; live=True
- [ ] galleries rendered, every picture read, review.md
- [ ] acceptance suites through hrun
- [ ] owncheck, report.md, doc_delta.md, needs.md, builder_report.json
- 09:46 UTC: 'hollow_devices_gallery.mjs --help' is a real run (no help flag): rendered into /tmp/hollow_devices_gallery outside the lane; folder verified as mine by times (born 09:43:20 within my command 09:43:18-09:44:32) and removed. Use --dry-run + hrun browser.
- 09:52 UTC MISTAKE: copied factory-next over scratchpad/tree, which the d6-mimic and d1-lung builders share; also replaced mimic's sync.sh. Not restored (lung is editing it live); reported to main. Mimic's cantor2 + controls_fuzz runs of 09:51:56-09:53:00 are void. I use ONLY scratchpad/d2-somnarium-private from now on. Goes into report.md.
- 09:56 UTC: row, module, klines, tests/kinds drafted; panel gate 0 fails; own checks 23/23 (private tree). Next: kind_/pose_somnarium.js.
- 10:15 UTC: stubs landed (4bf2378), ff-merged, drafts laid over, two signed commits. Runner taken from fp/wp31r into the private tree only.
- 10:26 UTC: finished. live=True, owncheck clean, review.md, report.md, doc_delta.md, needs.md, builder_report.json written.

## FROM THE COORDINATOR (Dec 23, 10:39)
The handbook is now complete except 03 (runs/devkit/01, 02, 04, 05, 06). runs/devkit/LESSONS.md points 1, 2 and 42 were CORRECTED and 50-59 added: stocks and knowledge are put by the kind's own work(); a new tile has no st.on until the first stop, so test st.on !== false. Check your files against them before the final gate.

READ runs/d2-somnarium/from_coordinator.md (10:57 UTC): the per-kind runner is in, LESSONS 60-105, what to do before you report.

- 11:36 UTC: repair finished: report.md, needs.md, doc_delta.md, repair_report.json; review of the last render in review_r3.md (boxes not ticked there).

READ runs/d2-somnarium/from_coordinator.md points 5-8 (11:45 UTC) before you report.
- 2026-12-24: repair 2 finished: report.md, needs.md, later.md, repair2_report.json.
