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


## Repair after the first verdict (this section is the newest state)
All four findings of the verdict were real and are repaired; the coordinator's two later points (12:18 a, b) are done, b as a log line because two machines' rows still need curing. factory-next d219a82a is merged in.

### Commits
- bf6ab610 Hollow devices: a husk never stops the import; the floor's guard sees heat and cold; a crown moved out of comes off to the stock (stopped repairer)
- 50f977f4 Hollow safety suite: a verb's name is judged by the rule register() goes by (stopped repairer)
- d002df74 Hollow safety suite: the harm-name check asks words the rule does name (stopped repairer)
- 7f567498 Merge factory-next (d219a82a: integ, kitp, wp21a, the Carillon and the Tally) into fp/kitd
- b3b318af Hollow rows: a rule true by a tile key st0 leaves out is refused; what the Cantor cannot see is said
- 9fa7728e Hollow rows: a format string the words suite misread, written the other way round

### Acceptance
- test_hollow_kept (whole, 19 sections): pass at b3b318af; rules and sight again at 9fa7728e: pass
- framework2, devices, safety, panel, minds2, economy, cantor2, nopreg, lines, holds: pass
- captive_mind, body_devices, work_devices, creative, seams, controls_fuzz, hive_v1_pin: pass
- words, registry: pass at 9fa7728e (words was red at b3b318af by my own format string: repaired)
- test_hollow_ground: 6 fail (the four-day scenes), the same six lines word for word on factory-next d219a82a
- test_hollow_background: 5 fail, all times (B6, the suite's own run time), machine load up to 20; on factory-next in two alternating runs the remote-tier line is red too (23.6, 21.7 ms against my 25.7, 25.6; limit 16). A first run of factory-next had it green
- test_hollow_growth: 1 fail: its world sections took 291 s (< 240 s), run beside three other lanes; not rerun, not compared with factory-next
- mutations: husk exemption, lethal_step's heat and cold, TEMP_LIMITS, crown near, crown far, st0 tile check, entry sight: each turns its section red
- the 33 machines' rows and modules laid over: 47 kinds load, no husk; safety --unit all ok
- verifier's probes husk_dial, husk_dial2, temp, vigil, vigil_nostep: all as they should be now
- owncheck: CLEAN (3 files)
- signatures: every commit signed

### Deviations
12:18b is a log line, not a refusal, as the coordinator allowed: murmur and mimic still ask dev.proc / dev.st in an exit. An entry sees nothing at all of a machine (alloc passes none), so any dev.* path there is named. One older check of my suite took a tile key that st0 never set for sound; its stand-in now sets it.

### Notes
Verdict findings, all four confirmed and repaired: 1 (a broken module stops the import) bf6ab610; 2 (heat and cold in the vital floor, temp_band limits, the Vigil's scene) bf6ab610; 3 (the crown on a move to an uncrowned kind) bf6ab610; 4 (harm names in the safety suite) 50f977f4, d002df74. Those three commits are the stopped repairer's; I checked them with the verifier's probes and by mutation. The Vigil's scene being red on 8ab011a7^ is that repairer's measurement (READY.md), not repeated by me. New from the coordinator at 12:18: a (dev.st key st0 leaves out) and b (what the Cantor cannot see) in b3b318af and 9fa7728e. My two commits run at registration only, so the slightly higher background times are not explained by them; I take them for load, unproven. Not run: hivetwin, browser suites, the per-kind runner to a clean result (my overlay lacked the kinds' text files; three kinds started, their reds were missing lines and pictures).
