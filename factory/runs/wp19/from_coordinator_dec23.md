# From the coordinator, Dec 23, 13:16 UTC (binding for the fix of wp19)

Your work list is runs/wp19/postverdict.json (8 findings). The re-verifier left tried patches: runs/wp19-rv/fix/ (2_drawn_by_nobody, 4_shut_on_her_model, 5_figure_boxes, 6_kick_place, test_hollow_crowd_manager.py). Read each, judge it, take what is right; they are proposals, not orders.

- Findings 1 (threads into her head), 2 (the wheel's seats) and 4 (a broken device's stand-ins) are repaired on fp/wp18-r2 (08f028a3, 3b83dbc3, da18336a, dc3d5962, 19e93454), which is in its last stage now. Your own branch fp/wp19-r2 starts from `factory` and MERGES fp/wp18-r2 first (git merge --no-ff, signed, with the attribution lines), so that your suite of the real manager with the real crowd (finding 8) is green on the whole. When fp/wp18-r2 gets a newer commit before you are done, merge it again.
- Findings 3, 5, 6, 7, 8 are yours. 5 exists in another form on factory-next already (198c9087, "A pose that keeps her face shut keeps it in the live figure too", fp/kitc): look at it first and take the SAME text, so that the branches merge by themselves.
- factory-next has moved much in web/js/hollow/standins.js, devices.js, entities.js and poses.js (kitc, wp25, hot1): before you report, prove `git merge-tree --write-tree factory-next fp/wp19-r2` is clean, or say exactly what is to be resolved and how, with the resolved text in runs/wp19/merge_notes.md.
- The new suite is named in docs/testing.md only through runs/wp19/doc_delta.md (the docs are merged by the coordinator).
- This machine is very loaded today: light suites through `hrun wp19 light`, one browser run at a time, no repeated runs of the same thing. Time budgets that go red under load are no findings.
