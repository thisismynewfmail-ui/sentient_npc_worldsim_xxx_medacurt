# INTEG - integrator of the preview branch (checklist, findings, evidence)

Base: factory-next f43b66c (Dec 23); merged d6a9bea (wp31s: 33 stubs, suites over 47 kinds) at a239b43. Worktree fp-integ, branch fp/integ.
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

## Reds that are only the clock (load average 30-55; each suite's logic green)
economy 3 s, logistics 3 s, growth stand-in sections 5 s, panel_math 5 s, registry 3 s and R-11 1.5 s, tools 10 s, cantor2 A12 3.0 ms
and pure 3 s, panel "a pass <= 0.3 ms", minds2 0.05 ms a tick, factory_client 0.05 ms a frame, decks' build steps.
