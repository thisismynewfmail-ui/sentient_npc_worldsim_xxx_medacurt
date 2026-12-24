# KITW builder report

Branch fp/kitw, base c838d9c; factory-next merged at 1418ad42 and 46b0af4b. Tip 98841b12. All commits carry a signature. Owncheck result at the end.

## Results (through hrun, on 98841b12)
| suite | result |
|---|---|
| test_hollow_captive_mind, test_hollow_minds2 (whole, heavy) | rc 0 |
| test_hollow_registry, _lines, _devices, _words, _panel, _people, test_hive_v1_pin | rc 0 |
| test_hollow_kind --live (14 kinds) | rc 0 |
| test_hollow (on c0f6afd6, not repeated after the ambient change) | rc 0 |
| test_hollow_background (timed) | rc 1, 7 FAIL; the same 7 on an export of factory-next 1418ad42 |
| test_hollow_plan_msg (on c0f6afd6) | rc 1, 5 FAIL; also 5 on that export |

One earlier light run of test_hollow_panel failed one timing check (0.584 ms against 0.3) while five other suites ran; alone (timed) it passed.

## Proof that the tests need the repairs
out/kitw/mut.py undoes one piece at a time in a copy: 23 of 23 caught (3 were not at first; the tests were tightened). mind_refusals: 17 FAIL with the old kindspec.py. The fixture check fails with the old ambient.py.

## Repro scripts
repro.py 1, 2, 3, 4, 6, 7, repro2, repro3 and repro5 no longer show their faults. repro.py 5 (an event's hope moves the feeling, not cm["hope"]) is unchanged: a known rule, no item. repro3 still lists demo.phrase because it never sends a phrase; minds2 covers that.
repro4 (broken drafts): captive_mind loads and other women keep their lines. With a syntax slip, importing the manager still fails in panel_text.py.

## Time of a tick of 40 women (ms, best of 6 minutes, before / after)
2.149/2.144, 2.185/2.122, 2.208/2.182, 2.134/2.127, 2.126/2.122; final tip 2.126/2.165, 2.158/2.145, 2.126/2.128. Medians within 1 %; worst single pair +1.8 %.

## Deviations
- Item 4 is not complete: panel_text.py is kitp's (patch in READY.md, not tried).
- fp/v1txt is not merged: its builder_report.json does not exist yet, and I changed the same lines without it. Resolution prepared.
- Item 13 and ambient.py as an allowed file come from from_main/coordinator_notes.md ("Added 11:00 UTC"), a newer copy of the brief; I added ambient.py to allow.txt myself on that word.
- v1 behaviour changed on purpose: will flags 0 when unconscious; the dim memory; event thoughts; joined memories and the cap of 40; the promise of help; neighbours by distance.
- holds.py and town_watch.py still write memories directly; joined by the fold only when tagged "hollow".
- A faint in the very update in which her device works a second: that one second still reads the old flag.

# Repair after the first verdict (tip 77f77b91; commits 03668b29, 77f77b91)
- Finding 1, confirmed, fixed: a new memory is weighed against the hive's lightest and left out when lighter; at a full memory and at the cap of 40. Limit: with not one free place and only one hive memory, a heavier newcomer still takes its place (probe2, 0 free: 0.95 replaces 'They put me in' 0.9).
- Finding 3, confirmed, fixed: _spoken_to runs on each line she hears.
- Finding 2, confirmed, NOT fixed on the branch: panel_text.py is kitp's. panel_text.patch tried in a copy: manager, panel, devices, panel_text, dev_echo import in all five cases; the new check fails without it; test_hollow_panel passes with it.
- Item 14 (added 11:03, missing from build and verdict): forget() in ambient and social. Nothing calls them until WP-30b does.
- Undoings (out/kitw/mut2.py): 12 of 12 caught.
- Suites through hrun: captive_mind, minds2 (whole), registry, lines, devices, words, people, hive_v1_pin, test_hollow, test_hollow_kind --live: rc 0.
- test_hollow_panel: failed twice on 'a pass <= 0.3 ms' while my other suites ran (0.321 ms the first time); passed the third time (0.114 ms), as did the base (0.098 ms).
- test_hollow_background (timed, under load): rc 1, 8 FAIL; an export of 46b0af4b gives those 8 and 2 timing-related more. test_hollow_plan_msg: 5 FAIL, the same 5 checks on that export.
- Tick of 40 women, ms, base 46b0af4b / before the repair / now: 2.122/2.110/2.121, 2.117/2.165/2.156, 2.134/2.123/2.141 (at most +1.9 % on base).
- owncheck CLEAN; both commits carry a signature. factory-next has since moved to 4d83f02a: not merged, nothing of it is needed here. fp/v1txt still has no builder_report.json: not merged; its prepared resolution predates these commits.

# Repair 2 (tip ffdb858e)
- Finding 2 (a repeated small memory outweighs a great one), confirmed, fixed: in `_remember` a memory's strength counts for 1 at most when it is weighed. New check in minds2 sec_memory (one place free, and none): red without the change, green with it, seeds 1, 7, 777. The verifier's a2.py: every newcomer of 0.5 to 0.9 is now kept, and the entry memory stays beside dreams of 0.3 and 0.4. At 0.5 the entry memory (0.9, faded to 0.50) still goes: the two weigh the same by then.
- Finding 1 (panel_text.py), confirmed, NOT fixed on the branch: the file is kitp's and nobody has allowed kitw to edit it. The patch still applies at ffdb858e; in a copy manager and panel_text import with all five faulty modules, and its check is red without the panel_text.py half. kitp's brief did not name the item.
- Suites through hrun on ffdb858e: captive_mind, minds2 (whole), registry, lines, devices, words, people, hive_v1_pin, test_hollow, test_hollow_kind --live: rc 0. test_hollow_panel: 0.304 ms against 0.3 beside other suites, rc 0 when rerun once (timed). test_hollow_background 8 FAIL, all among the 10 of factory-next 46b0af4b; test_hollow_plan_msg the same 5 as there.
- Tick of 40 women, ms, base 46b0af4b / now: 2.146/2.182, 2.165/2.174, 2.114/2.128 (at most +1.7 %).
- owncheck CLEAN; signed. factory-next (edca05be) not merged; fp/v1txt still has no builder_report.json.

# Repair 3 (tip still ffdb858e, no new commit)
- The one finding (item 4, panel_text.py): confirmed on ffdb858e and on factory-next edca05be (manager fails for slip, done, raise). NOT fixed on the branch: the file is kitp's and no note allows kitw to edit it.
- Patch tried again in copies of both commits: manager imports in all five cases, minds2 --no-world rc 0; without the panel_text.py half exactly its own check fails; test_hollow_panel (timed) rc 0 on factory-next with the patch.
- New: needs.md (the decision asked for) and the patch split by owner.
- The acceptance suites were not run again: the branch has not changed since the third verdict ran them.
