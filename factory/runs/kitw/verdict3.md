# kitw, round 3: FAIL (ffdb858e)

## Findings
- **bug**: Item 4 (finding 1 of the last verdict) is still open on fp/kitw and on factory-next: a syntax slip, an exception or a bad DONE/LOG table in one kind's klines file stops the import of the manager, and so the session. The repairer says so too. The cause is in panel_text.py, which is not in kitw's allowed files.
  - Evidence: verify/bad_import.py on ffdb858e: panel_text, panel, devices, dev_echo and manager FAIL for a syntax slip, a raised error and DONE = 5. panel_text.py still ends in a bare load_klines(), also on factory-next edca05be. With runs/kitw/panel_text.patch applied in my own copies, of ffdb858e and of ffdb858e merged with factory-next, those five modules import in all five cases and test_hollow_minds2.py --no-world, with the patch's own check, gives rc 0 in both.
  - Fix: A coordinator decision, not more kitw code: either kitp applies runs/kitw/panel_text.patch (both halves), or panel_text.py is added to kitw's allow.txt and kitw commits it. Until one of them happens every further verification of fp/kitw fails on this same point.

## Checked, in order
- Finding 2 of the last verdict (a repeated small memory outweighs a great one): fixed at the root in _remember's weight(). a1.py and a2.py no longer show it; every new memory of 0.5 to 0.9 is kept after 12 repeats of a dream of 0.3 to 0.5
- The same fix attacked with 40 repeats, importance 0.3 to 0.7, the cap of 40 with 39 repeated small memories, small memories between, and a device's direct writes folded: the great newcomer is kept each time
- Undoing the fix in my own copy makes exactly the new check fail
- First verdict's findings 1 and 3 stay fixed (probe.py, probe2.py)
- The three repair commits read in full: a gpgsig header and the attribution lines on each; owncheck CLEAN (4 files); no check removed or loosened
- Content boundaries: the code, texts and check strings added by the repairs hold nothing sexual, reproductive or gory; no player verb added

## Tests
- captive_mind, minds2 (whole), registry, lines, devices, words, people, test_hive_v1_pin, test_hollow, test_hollow_kind --live: rc 0 on ffdb858e
- test_hollow_panel (timed): rc 0 at the first run
- test_hollow_plan_msg: rc 1, 5 FAIL; the same 5 checks on 46b0af4b and on factory-next edca05be
- test_hollow_background (timed): rc 1, 7 FAIL; the same 7 checks on 46b0af4b; edca05be fails these and 3 more (10)
- bad_import.py on the branch / with the patch / merged with factory-next and the patch: manager fails in 3 of 5 cases / imports in all 5 / imports in all 5
- minds2 --no-world with the weight fix undone: rc 1, 1 FAIL: the new check
- minds2 --no-world on the merge with factory-next, both sides of the conflict kept, patch applied: rc 0

## Notes
Everything kitw may edit is right; only the ownership of panel_text.py keeps this from PASS. Merging into factory-next conflicts in one place in tests/test_hollow_minds2.py: keep both sides. The patch applies to that merge with offsets only. Accepted limit, no change asked: with almost no free place an old great memory that is never refreshed fades below a fresh or repeated smaller one within days and gives way (in b1.py 0.95 gave way to 0.45 after 4 game days with no free place); this is ordinary forgetting, as the last verdict said. Item 14 has no effect until WP-30b calls forget(), and the fp/v1txt merge still waits for its builder_report.json. Not repeated: the timing of 40 women, the repairers' earlier 12 undoings, the word scan of the whole package. No browser run: no client file changed. My worktree is removed; my probe and logs are in out/kitw-rv3 and runs/kitw-rv3.
