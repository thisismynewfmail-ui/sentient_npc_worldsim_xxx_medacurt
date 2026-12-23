# kitd: report

Every numbered item but 7 and 8 (kitw's) and the four added at 11:00 and 11:03 are repaired on fp/kitd, each with a check that failed first. What a builder can rely on: READY.md. What others must do: needs.md.

## Commits
- a48d7753 Hollow devices: her time out of the world is hers, blood and all, however short
- 5b468841 Hollow devices: the doors ask hollow.takeable, and so does the plan
- 6b52b9d2 Hollow devices: declared colours for a new machine; the crown off on every way out
- aff71ced Hollow devices: a place can be kept for whom it is for (Kind.slot_ok)
- a8c7d00b Hollow devices: a dead husk for a kind that did not load; a save may hold junk
- 41b60713 Hollow rows: what a rule may ask, whom a touch may reach, each refused at the door
- 8ab011a7 Hollow devices: session_done has the last word; no body takes a long step
- 46927eda Merge factory-next (4d83f02: the kits, the runner, the machines' sigils) into fp/kitd
- 607cd082 Hollow background: forget(hid=None) lets go of what is kept of a hive
- ba39d181 Hollow devices: the crown's line in the log is a factory hive's only
- 0ab27ced Merge factory-next (edca05b: devices.js and its suite repaired) into fp/kitd
- 8b904b50 Hollow: refusals in plain words; the safety suite over 47 kinds

## Acceptance
- test_hollow_kept (every item; junk also exhaustive: 6304 loads): pass
- framework2, devices, registry, words: pass
- safety (3 red before my work: 2 judged the stubs, 1 a kind the hive lacks; suite repaired): pass
- holds, captive_mind, body_devices, work_devices, creative, hive_v1_pin: pass
- minds2, panel (one timing check each red under load, green with timed): pass
- economy: E11 repaired and green; one red: the suite's own run time (< 3 s), red without me too
- ground (kits' suite): all but the four-day scene: 2 red (deck bank 0.12 and 0.27), same without me
- background: 12 red, the same as before my work
- cantor2: 3 red, all timing (A12, run time), same without me
- growth: 10 red (U6 two, W1 six, two run times), the same without me
- controls_fuzz: 1 red: S4 stops at ECO._fail, which factory-next does not have; the rest green
- hivetwin --self-test: 1 red (the power cut lever), same without me
- per-kind runner, 7 kinds, same files with and without my framework: one difference: 2 of the Stepmill's own checks expect the crown to stay on, against item 3
- per-kind runner, 43 live kinds over my branch: 5139 ok, 33 failed; the kinds' own branches are still moving
- every hollow module imported first, 33 machines laid over: 47 kinds, no husk
- owncheck: clean, 6 files
- signatures: every commit signed

## Deviations
- 0a: the refusal's code is 'not one it takes' (fp/nopreg's text, taken over verbatim), not the brief's words; a woman already held may still be moved.
- My suite is tests/test_hollow_kept.py: kits merged another tests/test_hollow_ground.py first.
- 5: a husk is written for the log; the v1 hive's log gets no line about a crown (its beat is pinned by the economy suite).
- 9: dev.proc keys cannot be declared, so the check refuses a rule only when a machine just made satisfies it by the missing key; that spares the written rows of Shelf Ward, Mirror Hands and Vigil.
- 14: changed: session_done's order, cap_vol without session_s; the rest is documented in READY.md. The Harvest Frame is spared the cap_vol check.
- alloc.py: two lines changed for 0a and 4. test_hollow_safety.py: scope repaired.
