# KITW re-verdict (round 2, fp/kitw 77f77b91): FAIL

## 1. bug
Finding 2 of the first verdict (item 4) is still open: a syntax slip, an exception or a bad DONE/LOG table in one kind's klines file stops the import of the manager, and so the session. The repairer says so too: panel_text.py belongs to kitp and is not in kitw's allowed files.

Evidence: verify/bad_import.py on 77f77b91: panel_text, panel, devices, dev_echo and manager FAIL for a syntax slip, a raised error and DONE = 5. factory-next edca05be still ends panel_text.py in a bare load_klines(). With runs/kitw/panel_text.patch in my own copy, manager, panel_text and dev_echo import in all five cases. The panel_text.py half also applies to factory-next (dry run, 4 lines offset).

Fix: Apply runs/kitw/panel_text.patch: either kitp does, or the coordinator allows kitw to edit panel_text.py. The patch's check in test_hollow_minds2.py goes in with it. No further code from kitw is needed.

## 2. minor
Finding 1 is fixed for memories made once, but not against a repeated small one. Repeating lifts a memory's strength to 2.0, while a new memory is weighed at strength 1. So with her memory full, a small thing that keeps happening outweighs a great one: the great one is thrown out, or is refused after its once-a-hold flag is already set, and never comes back. This is the original fault in a narrower state.

Evidence: out/kitw-rv2/a1.py and a2.py (log runs/kitw-rv2/logs/*_a2.log), her memory full of strong life memories. (a) One free place, the entry memory (0.9), the same dream of importance 0.3 six times in an hour (weight 0.58), then a memory of 0.95: the entry memory goes (its weight had faded to 0.50), the dream stays. (b) No free place, the same memory once a day for 12 days: at importance 0.3 it makes _remember return None for a new memory of 0.5, at 0.4 for 0.7 and below, at 0.5 for 0.9 and below. The callers set the flag first (`if mem and _flag(ah, 'ev:' + ev)`). The new check uses only small things that all differ, so it does not see this. Reach is limited: it needs about 219 lasting memories, and the only repeating device writer I found on the device branches is somnarium's dream (0.3).

Fix: In _remember's weight(m) cap the strength at 1: min(1.0, mem.strength(m, now)) * imp, so repetition keeps a memory fresh but never makes it greater than its importance. Add a check: full memory, one small memory repeated eight times, then a great one; the great one is kept and the small one gives way.

## Checked and fine
- Finding 1 as reported: probe.py and probe2.py no longer show it; twelve different small things push out neither the 0.95 memory nor, from one free place up, the entry memory
- Finding 3: probe.py part 1 now gives +0.2, 0, 0, 0 with other talk in between; _spoken_to runs on every line that _reply answers, and 60 s of silence starts a new conversation
- Item 14: ambient.forget and social.forget cover the hive-keyed runtime tables of both modules (_V1, _DECKS, _GROUPS); idempotent; no caller until WP-30b, as the brief says
- Both repair commits read in full: each has a gpgsig header and the attribution lines; owncheck CLEAN (4 files); no check was removed or loosened
- Content boundaries: the added code, texts and check strings hold nothing sexual, reproductive or gory; no player verb added
- At a full memory her release still leaves its memory (a1.py part C)

## Tests
- captive_mind, minds2 (whole), registry, lines, devices, words, people, test_hive_v1_pin, test_hollow, test_hollow_kind --live: rc 0 on 77f77b91
- test_hollow_panel: light, beside other suites: 1 FAIL (a pass <= 0.3 ms, 0.675 ms); rerun once with timed: rc 0
- test_hollow_background (timed): 8 FAIL; the same 8 checks fail on 46b0af4b, which had 10
- test_hollow_plan_msg: 5 FAIL; the same 5 on 46b0af4b
- The repairer's 12 undoings, rerun in my own copy: 12 of 12 caught
- minds2 and captive_mind on fp/kitw merged with factory-next edca05be in a scratch copy, both sides of the conflict kept: rc 0
- bad_import.py on the branch / with the patch in a copy: manager fails in 3 of 5 cases / imports in all 5

## Notes
For the merge: factory-next already holds kitw at 98841b12. Merging 77f77b91 conflicts in one place in tests/test_hollow_minds2.py (sec_forget beside kitm's main_kinds); keep both. Accepted limits, no change asked: with no free place she keeps few hive memories, and new ones lighter than those are not kept (the first verdict proposed this rule); in a full memory a 0.95 memory that is never refreshed gives way to a 0.3 one after about 7 days, which is ordinary forgetting. If a language model answers the player, _reply is not called, so that line does not renew the conversation; by reading npcs.player_talk, not run. I did not repeat the 40-women timing, and ran no browser suite (no client file changed). The background and plan_msg base was 46b0af4b (the commit merged into the branch), not the newest factory-next. My worktrees are removed.
