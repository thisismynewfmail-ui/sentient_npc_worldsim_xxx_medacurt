# kitw, verdict 4: FAIL (ffdb858e)

## Finding (bug)
Item 4, the only finding of the last verdict, is still open on fp/kitw (ffdb858e) and factory-next (edca05be): one faulty klines file stops the import of the session. Repair round 3 made no commit and says so. The cause is the bare load_klines() at the end of panel_text.py, which is not in kitw's allowed files, so the repairer was right not to edit it; but the fault is real and the brief asks for its repair.

**Evidence**: On ffdb858e verify/bad_import.py: manager, panel, panel_text, devices and dev_echo FAIL for slip, done and raise. My out/kitw-rv4/sess.py: sentient.sim.session itself fails to import for a syntax slip, DONE = 5, a DONE key of another kind, LOG = 7, a missing module and a KeyError. With runs/kitw/panel_text.patch in a copy, session and manager import in all of these, the other 33 kinds keep their panel words, a half-good module leaves nothing behind, and test_hollow_minds2.py --no-world with the patch's check is rc 0.

**Fix**: One coordinator decision: kitp applies runs/kitw/panel_text.kitp_half.patch, with panel_text.kitw_half.patch going in with it or after it; or panel_text.py is added to kitw's allow.txt and kitw commits both. Another repair round without that decision cannot change this verdict.

## Checked and right
- The three repair commits read in full: a gpgsig header and the attribution lines on each; owncheck CLEAN (4 files); no check removed or loosened; round 3 added no commit
- First verdict's findings 1 and 3 stay fixed (probe.py, probe2.py)
- The repeated-memory finding stays fixed (a1.py, a2.py, b1.py), also after a JSON save and reload of her mind: on 3 seeds, 8 and 25 repeats, the 0.95 newcomer and all her life memories are kept
- Undoing the weight cap in a copy makes exactly its own check fail
- Content boundaries: the lines added by the three repair commits hold nothing sexual, reproductive or gory; no player verb added

## Tests
- captive_mind, minds2 (whole), registry, lines, devices, words, people, test_hive_v1_pin, test_hollow, test_hollow_kind --live: rc 0 on ffdb858e
- test_hollow_panel (timed): rc 0 at the first run
- test_hollow_plan_msg: rc 1, 5 FAIL; the same 5 on factory-next edca05be
- test_hollow_background (timed): Branch, 5 runs: 10, 8, 7, 7, 7 FAIL. Merge base 46b0af4b, 5 runs: 7, 10, 7, 7, 7. edca05be, 1 run: 10. The same 7 appear in the listed runs of all three; the rest are B6 timing checks that come and go on both sides, on a loaded machine
- bad_import.py and sess.py, branch / copy with the patch: session and manager stop / import in every case except SystemExit

## Notes
kitw's own files need no further change that I found. Not covered by the patch, no change asked: a klines file that raises SystemExit still ends the import, since the patch catches Exception only; and a LOG template with an unclosed field ('%(oops') is accepted by panel_text both with and without the patch, which is kitp's to judge. Accepted limit, as in earlier verdicts: with almost no free place the entry memory fades and gives way after many repeats of a small one (25 in my probe). Item 14 has no effect until WP-30b calls forget(). When merging into factory-next, tests/test_hollow_minds2.py conflicts in one place, keep both sides (earlier verdict, not repeated by me). I did not repeat the timing of 40 women, the earlier 12 undoings or the merge trial, and ran no browser suite (no client file changed). My worktree and copies are removed; scripts are in out/kitw-rv4, logs in runs/kitw-rv4.
