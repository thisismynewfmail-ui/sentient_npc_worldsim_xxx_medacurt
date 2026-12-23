# KITW verdict: FAIL (fp/kitw 98841b12, base factory-next 46b0af4b)

## Findings
1. **bug** With her memory full, each new hive memory pushes out the hive's previous one, however important: a trivial dream replaces 'They put me in ...' (0.9) or 'they read my town out of my head' (0.95). The once-a-hold flag stays set, so it never comes back. This is against the aim 'everything that happens to her is remembered once'.
   - Evidence: captive_mind._remember: when len(mem.items) >= CAP and nothing is faded, out = min(own), and the new memory always enters without being compared. verify/probe2.py: with 0 free places, after an entry memory, one of importance 0.95 and 12 small ones (0.3), only the last small one is left; with 1 free place the entry memory is lost; with 2 or more both stay. The suite only checks that her own life is kept and that the newest memory is there. It needs a memory of 219-220 items with none under strength 0.1, so it is not common.
   - Fix: Compare the new memory with the weakest of the hive's own (strength x importance) and leave the new one out when it is weaker, or keep a small reserve for the hive's strong memories. Never evict a stronger, once-flagged memory for a weaker one. Add a check: full memory, one strong hive memory, then ten weak ones; the strong one stays.
2. **bug** Item 4 is not met in the running game: a syntax slip, an exception, or a bad DONE/LOG table in one kind's klines file still stops the import of the manager, and so the session. The builder reported this; the rest of the cause is in panel_text.py, which is kitp's file.
   - Evidence: verify/bad_import.py with a faulty extra klines module: importing devices, panel_text, panel or manager fails for a syntax slip, a raised error and DONE = 5. An overlong line or LINES = 3 no longer stops them. panel_text.py ends in a bare load_klines().
   - Fix: kitp applies the loop from kitw's READY.md at the end of panel_text.py (with 'from ..core import errors'). I tried it in a copy: manager, panel_text and dev_echo then import in all five cases, with the kind named in the log. Add a check that imports sentient.hollow.manager with a faulty module.
3. **minor** A promise of help counts again in the middle of a conversation. Code comments and READY.md say 60 clock seconds of silence end a conversation, but only another promise renews the clock; other talk does not.
   - Evidence: captive_mind._promise is called only for the 'help' intent. verify/probe.py part 1: promise +0.2, a question at 30 s, another at 60 s, a promise at 90 s gives +0.1, with no gap longer than 30 s.
   - Fix: In _reply, renew the time of the conversation on every line the player says to her (p['t'] = now when a promise record exists), and test it with other talk in between.

## Checked, in order
- The 4 change commits read in full as their net diff; the 2 merges equal the automatic merge; each has a gpgsig header and the attribution lines; owncheck CLEAN against allow.txt, where ambient.py is allowed by the 11:00 addition to the brief
- Item 1: will flags 0 on the face update; one dim memory on waking and on release; a kind's own faint row is used
- Items 2, 3, 5, 6, 8, 9: the repro scripts no longer show the faults
- Item 7: equal memories of one hold join, a second hold gets its own, 40 at most, her life memories kept (except for finding 1 on the hive's side)
- Item 10: whisper pairs by distance in one hall, in one machine and across two; trunk taps tie nobody (suite checks and their undoings)
- Item 13: a kind without places is a sight only while on; its text speaks of nobody held in it
- Rows on the 33 device branches through the new kindspec._mind: only galley, shelfward and ignition refused now, each named clearly; mindseye passes already
- Content boundaries: the added texts and names hold nothing sexual, reproductive or gory; a word search of the added lines found nothing; no player verb was added
- Tick of 40 women, three pairs: base 2.134 / 2.135 / 2.244 ms, branch 2.123 / 2.103 / 2.262 ms

## Runs
- captive_mind, minds2 (whole), registry, lines, devices, words, people, test_hive_v1_pin, test_hollow, test_hollow_kind --live: rc 0 on 98841b12
- test_hollow_panel: 1 FAIL under load (a pass <= 0.3 ms); rc 0 when rerun once with timed
- test_hollow_background (timed): 9 FAIL on the branch and the same 9 on factory-next 46b0af4b; the builder's count of 7 was against 1418ad42
- test_hollow_plan_msg: 5 FAIL on the branch and the same 5 on factory-next 46b0af4b
- The builder's mutation script, rerun in my own copy: 23 of 23 undoings caught
- repro.py, repro2, repro3, repro5: named faults gone; repro.py 5 (an event's hope does not move cm['hope']) unchanged, not an item of this package
- verify/probe.py, probe2.py, bad_import.py, rows.py: findings 1-3; the rest as described

## Notes
Finding 2 needs kitp or permission for panel_text.py; findings 1 and 3 are kitw's. fp/v1txt is still not merged because its builder_report.json does not exist, as the brief allows; I did not check the prepared resolution. By reading devices.py: when she faints in the same update in which her device works its second, that second still reads the old will flag (the builder says so too); the cure is in devices.py (kitd), and READY.md does not route it. alien_lines imported before captive_mind still fails on a faulty klines file; importing the manager gets past it once panel_text is repaired. I did not rerun repro4.py itself; bad_import.py covers its cases. No browser run: no client file changed. My worktrees are removed.
