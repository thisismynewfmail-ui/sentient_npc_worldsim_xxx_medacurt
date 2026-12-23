# INTEG - integrator of the preview branch (checklist, findings, evidence)

Base: factory-next f43b66c (Dec 23); merged d6a9bea (a239b43), edca05b (a59a6a3), e71e037 (8a17475). Worktree fp-integ, branch fp/integ.
WP-30 (fp/wp30) wires the live v2 beat and has its own needs.md (N1, N2: no loom / memory / echo / wheel is staffed out of the
world - cantor.py, alloc.py): not repeated here.

## Checklist
- [x] coordinator_notes, decisions, plan 0-0.4/4/5/9/App A,C, reports of wp21a, wp22, wp16
- [x] reproduce the known reds on fp/integ and on `factory` (baseline), separate load from real
- [x] 1 hivetwin --self-test: a planted harmful answer instead of the v1 Cantor's habit (5ef89da)
- [x] 2 test_hollow_background: B2, EQ end of day, EQ staffing, sec_b4 IndexError, D6 (e1d6db1) - B6: see F6
- [ ] 3 economy 3.45 s, cantor2 A12, panel_math 8.6 s, registry 17 s, tools 13 s, minds2 0.0586 ms: timing only? (timed lane)
- [ ] every suite of plan 4.3 that exists: light, node, heavy, browser
- [ ] the real server: small + large v2 hive by F6's path, 2 game hours near/far, every panel, save, reload
- [ ] merge factory-next if it moved; owncheck --base factory-next; report.md, doc_delta.md, builder_report.json

## Findings (check | cause | whose code | what was done)

F1. hivetwin --self-test, "a harmful lever through the hive's answer is caught" | the test counted on the v1 Cantor staffing the
wheel with rested women when the power is cut; the Cantor v2 gives no such order | the test (WP-05) pinned a v1 habit | a planted
answer (a wrapped cantor.decide that sends the berths' women to the wheel by background.move while generation < need), with two
controls. 5ef89da.

F2. B2 (the loom's strain), sec_b4 IndexError, D6 (nobody held after three one-day steps) | WP-21a's session clock sets a woman
down at her session's end + 25 clock s: the sections were written when nobody ever left a device by herself | the tests pinned a
stub's behaviour; and a seam: out of the world the bound fell at the end of the beat, not at its clock time | WP-21a's two
hand-over patches applied (background._bounds, economy's landing with no destination, the suite's `outlast`). e1d6db1.

F3. EQ at the end of the day (remote stock.gel 28.51 against 27.86) | the vines' multiplier read the deck's heat at the END of the
beat: a long beat saw only the emptied, cooled halls | economy.py (WP-ECONZ), seen only once women really move (WP-22) | the mean
heat over the window (_Window.heat_mean, _mult_over). e1d6db1. Rest: a kind whose own work() puts through ECO.made() still reads the
beat's end (the code already routes that to WP-21).

F4. A woman's own mending depended on how often her hive was looked at (up to 1.48 game hours over three days between a near and a
remote hive) | the beat gave its whole drift to whoever was out of a med_drift kind at its END | the seam of beat2 / economy /
background | her drift given at each change of place, for the exact hours; two new checks (sec_eq, sec_beq). e1d6db1. Mutants
`heat`, `went`, `bounds` each turn one check red (out/integ/bgmut.py).

F5. A player's power cut keeps three drained women in the Frame an hour longer than their twins (audit F1(2)) | under the tag the
needs phase stops; every berth and cradle is full, so their exits find no place, and pens are never offered | WP-22 (alloc.py), and
WP-21b (the Frame has no session end) | NOT changed here: runs/wp22/from_integ.md, runs/wp21b/from_integ.md, with scripts.

F6. B6's times | see the counts below: the machine's load (30-55 on 4 cores) inflates every ms; the trunk itself fails B6 here |
load; plus WP-22's real decisions (peak x2.5, inside B6 on WP-22's own calm runs: 2.49 / 5.58 ms), plus 2,700 calls a beat of mine |
Devices.bounds_due reordered (97c9df0): 1,100 of them gone.
   thousands of Python calls a beat, mean / max (out/integ/bgcount.py: no clock in it)
              near            far             remote
   trunk      23.1 /  36.8    52.0 /  67.6    108.7 / 109.9
   f43b66c    26.0 /  91.3    74.8 / 102.9    136.6 / 143.4
   97c9df0    27.6 /  92.9    76.2 / 104.2    138.2 / 145.0

F7. test_hollow_chores.py, "the reaching styles bring the hand within 0.35 m" red in 1 of 3 finished runs (no JS changed here; the rate is not known) | a model starts at
t = Math.random() * 10 (person.js:492) and the check measures from 1.5 s after the work begins: from start phase 9.3 the drone's
left hand is still arriving (0.410 m, always, that phase alone of 200) | the suite (WP-26), unseeded | runs/wp26/from_integ.md.

F8. "EQ at the end of the day" red after the 33 stubs came in (remote stock.resin 0.191 against 0.0016, calm 0.24 against 0.135; the same numbers in every
run) | the stand-in hive (hollowstand.v2_hive) made a device of every REGISTERED kind: 35 stubs in the small plan, whose Censer burnt the cradles' resin; the game
builds live kinds only (manager._make_record since WP-31) | the shared stand-in pinned the time before the stubs | v2_hive: live kinds only, or those its caller
names. 7e94fba. **Will come back when the Censer goes live (WP-D5.1)**: a stock that runs dry holds what was made within the last beat (0.0016 / 0.032 / 0.19 = one
beat's make at 1 / 20 / 120 s) and a line's maker reads the beat before's satisfaction - the design's own "one-beat lag on satisfaction" (ECONOMY 2.4.1). B-EQ's 15 %
(floor half a unit) holds; only the strict end-of-day check cannot: it needs a stock's own beat of makes as its tolerance then.

F9. RL (sec_reload): ValueError, NaN to integer, in background.work_one | a junk clock (NaN in a save) passed the shortcut `type(wt) is float`; with a woman in the
device the beat raised in the middle | background.py (WP-17), hidden because the check had put it on an empty device | read as junk; the check plants one where someone is
and one where nobody is. 7e94fba.

F10. B-EQ with the real Cantor (no suite runs it: run_eq is Frozen) | out of the world a session that ends between two decisions leaves her loose beside the machine, and
nobody fetched her: the further the hive, the more (decisions 30 / 40 / 120 s apart) | the seam between the session clock (WP-21a), the Cantor (WP-22) and the background
(WP-17) | repaired by WP-30 on its branch (600efcf: foresee, catch, turned_away, land_between), not here; measured with out/integ/beqlive.py, beqlive2.py; KITS told
(runs/kits/from_integ.md: it had begun a second repair), WP-30 told (runs/wp30/from_integ.md).

F11. Bounds on time by the wall clock (the coordinator's rule) | econz, logistics, growth --unit, panel_math, minds2 M8, background (B6 and the suite) | the suites | go by
hollowstand.Pace now (the preview's own fixed piece of work, 96ed3bc). Under load 45-50: B6 near 1.68 / 4.99 ms, far 4.32 / 6.21, remote 6.68 / 10.80, three hives
near 2.00 / 6.49, far 6.25 / 11.73 (all within; WP-22's calm runs: near 2.49 / 5.58, far 4.96 / 6.57).

## Reds that are only the clock (load average 30-55; each suite's logic green)
economy 3 s, logistics 3 s, growth stand-in sections 5 s, panel_math 5 s, registry 3 s and R-11 1.5 s, tools 10 s, cantor2 A12 3.0 ms
and pure 3 s, panel "a pass <= 0.3 ms", minds2 0.05 ms a tick, factory_client 0.05 ms a frame, decks' build steps.

## Resumed Dec 23, 23:48 UTC (machine restarted, nothing else running)
- a6a77a1d holds everything of from_main/uncommitted.patch. Merged factory-next be88ae38 -> 4b44e368 (clean, signed).
- from_wp31s: its four growth points are all in the tree already (HS.lives, K.live in grow_device and W1/W2, U4, U6 under lives()).
- Light run of 13:03: reds were chores (0.051 m against 0.05, 1 of 4 runs), decks (a build step's ms under load), tools (10.3 s < 10 s), background B6 far max 13.41 ms.
- liveserver: small hive green; "founded large harvest" failed in 1 s on fp/integ and on the wp30 trial tree: open.

F12. chores suite, "on her side in the Hush Cradle" red since main came in | main's skirt goes round the kneecap; the fixed 0.45 m is less than her own knees reach at
1.67-1.85 m | the test (WP-26) pinned the old cloth | judged past her own legs (0.08 m); mutant (floor rule on for a turned figure) 0.30 m, red. runs/wp26/from_integ.md.
