# Verdict, server and mind: d5-ganglion at ba0eb145: FAIL

1. **bug** Shunting (the care verb) does not rest her mind: with the signal led round her she still 'screams into the nerve' and recites orders, while the panel says 'She rests'.
   - Evidence: verify/p4.py: 8 women, 40 s after the shunt: scream 142 of 320 samples, relay 125, fear 21, tap 21, drift 11. She says 'I can't make it stop, so I'll make it loud!' and 'Somebody's dropped a crate on deck one. Even I felt that.' with fidelity 0. verify/p3.py text: h.who.doing 'letting their orders pass through her' beside word 'The signal goes round her by the outer vein. She rests.' Ganglion.scores() never looks at live()/through(); the same holds for a dark, grounded, spent or unpowered knot.
   - Fix: dev_ganglion.py: let scores() know whether anything passes through her (e.g. feel() stores through() in cm, scores() reads it). When nothing passes: scream and tap near 0, relay well down, drift up. Add a check in tests/kinds/ganglion.py: shunted, no scream mode and no relay line; the panel's 'doing' agrees with 'word'.
2. **bug** No real-time floor on the scream (nor on the order event): the gaps are clock seconds only, so at 60x the shriek and the 3 s light flood repeat almost twice a second.
   - Evidence: verify/p3.py screams60: two knots of one deck, scream pinned at 1: x1 0.05 hollow_scream a real second, x60 12 in 6.5 real s = 1.85 a real second. every(ah,'scream',now,45.0) and every(ah,'order',now,40.0) are clock seconds. Plan 2.0 asks for 'real-time floors on chatty events, proven at 60x'; LESSON 67. With unpinned minds at 60x I saw 2-3 screams in 6 s from three knots.
   - Fix: Add a floor in real seconds (session ticks) beside the clock gap, for the fx/log/event of a scream per deck and for 'order'; a 60x check in the kind's own file.
3. **bug** A damaged save does not heal: junk in proc.s, proc.ord or the counters n/gl/sc/tp makes tick, work or scream raise again and again, and with a bad s or ord the procedure or the nerve line stops for that device.
   - Evidence: verify/p1.py junk: in 98 of 682 cases a direct call after 60 s of running still raised; the framework's log shows tick and work raising too. proc.s = None/'x'/{}: place() 'len() of NoneType', 'str does not support item assignment', KeyError 0; proc.ord = 5: hear() 'int is not iterable'; proc.ev = nan/inf: tick() raises once, then it is gone; s.n or s.gl = None/'x'/nan/inf/[]: int() raises. LESSON 74: junk in a save must heal, not raise every beat.
   - Fix: place(): replace a non-list s; clean each record field with f_/bool on read. hear()/tick()/vals(): isinstance list checks for ord and ev; int(f_(...)) for n, gl, sc, tp.
4. **bug** The panel's meter 'What the crowns get' shows a number nothing in the game uses.
   - Evidence: verify/p1.py grip: nerve 0.50, the panel shows 0.85 (0.7 + 0.3 nerve); economy._grip_f, the one place that uses the nerve for crowned work, gives 0.925 (0.85 + 0.15 nerve); holds._crown_grip reads no nerve at all. needs.md 6 discloses the holds.py half but not that the economy's number differs. The brief: 'every reading true'.
   - Fix: Until holds.py reads the nerve, show ECO._grip_f's value and say what it is (the hold on crowned labour); or remove the meter. When holds.py gets the design's formula, take one shared function for both.
5. **bug** Live=True turns two shared suites red on the merged trunk: definition of done 1 and 6 are not met.
   - Evidence: Rerun: test_hollow_registry.py 1 fail on the branch, 0 on factory-next edca05b (kindspec in a clean interpreter loads life.mind through kindspec._event). test_hollow_cantor2.py (timed) 5 fails on the branch, 3 on factory-next: F2 on the live registry and the purity of alloc are new; both A12 timings and the total time are red on the base too. test_hollow_kind.py is red by U-E with every seed tried (runner reads the maximum of three decks). The causes are in shared code (needs.md 3, 4, 9), as the builder says.
   - Fix: Coordinator: route needs.md 3 (runner reads the device's own deck) and 4 (emotion names as plain data in kindspec) before this merges; F2 needs shelfward or somnarium live first, or a live-subset rule. Then rerun the three suites; else set live=False until then.
6. **bug** Breaking a deck's only knot gives the hive a better nerve than an empty one; with every knot broken the line freezes at its last value. Shared code (economy.lines_settle), not in needs.md; the page says 0.5 when none carries anything.
   - Evidence: verify/p3.py broken_line, knots on all three decks: empty and whole 0.50, broken 0.99. One knot only: grounded 0.00, then broken: still 0.00 six game hours later with no hold left. lines_settle leaves broken makers out of `built`, so `built == []` reads 'no relay built' = 1.0; with no maker left at all the whole nerve block is skipped.
   - Fix: needs.md for economy.py: count broken relays as built and unstaffed (0.5), and settle the line when all makers are broken. Until then Ganglion could hold the deck at UNSTAFFED from another deck's knot. Add a check.
7. **minor** Her inner text is false once the knot is quiet.
   - Evidence: verify/p3.py text: shunted, filaments lifted: 'The plates are warm under your palms; something light rests on your hair and hums.' The plates read 0.0 and the threads are up. With strain over 0.15 it speaks of 'the light in the plates' also when they are dark.
   - Fix: body_text(): branches for shunted, dark/grounded and fil == False.
8. **minor** The fatigue of a shift out of the world is lost when she is let out there.
   - Evidence: verify/p1.py farnear: eight game hours out of the world, back while seated: energy 0.95 -> 0.47; released by record after the same hours: 0.95 -> 0.95. The spent energy (s['en']) is dropped by on_free. She passes the entry gate (energy >= 0.7) again at once. LESSON 95.
   - Fix: In on_free with n None, write s['en'] into her record's body energy; if the framework offers no door for that, a needs.md line for devices._body_told.

## Checked and right
- The final server files, words, tests and page read in full (not each commit's own diff; the two client files not read); all 7 commits signed, attribution right; owncheck CLEAN, exactly the 7 files; no .pyc
- Row against integration row 33 and plan D5.4: block 517, decks and halls, 1 place, draw 0.01, shed 3, 8 h shift, entry, exit, stop 0.6, energy -0.06, strain 0.075, headache cap 0.25, conscious_floor 0, chores restart and rejoin, verbs and effects
- nerve = mean of alert x (1 - noise); a fainted woman carries nothing; screams 20 s apart, slack 60 s, other decks not counted (the kind's own checks, code read)
- One long step equals many short ones; in and out of the world mid-shift agree on strain; plain JSON round trip mid-shunt is identical
- Rumours: strike and route really reach social.py, in and out of the world
- Release in order, broken knot, next woman after a shunt starts with a closed junction
- Hidden player (alarm.hidden forced true in the stand-in, test_hollow_creative.py not run): rod and full release raise no alarm and leave no note
- 6000 junk panel messages: no exception, she stays held (weak: no message changed the device at the end, so most were probably refused early; the fuzz suite's 200 walks are the better proof)
- Floor probe, 12 profiles x 40x/200x x in/out over 2 game days: nobody dies, no blood lost beyond her starting state, headache within its cap (out of the world only the end state was read)
- Shunt does not raise fear or stress against its twin (12 seeds)
- Hearing another scream raises the rate (9.0 against 5.1 in 350 s, three knots) but does not run away
- Content boundaries in every string, line, persona, log and the page: nothing sexual or reproductive, clothed, no needles, no harm verb; the grounding never passes through her; the strike's answer is rest

## Runs
- test_hollow_kind.py --kind ganglion (default seed, 3, 99, 2026): RED each time: 143 ok, 1 failed (U-E, runner), 1 skipped (U-C, no chores.py)
- test_hollow_registry.py: RED 1; factory-next green
- test_hollow_cantor2.py (timed): RED 5; factory-next RED 3
- test_hollow_panel_kind, panel, panel_math, minds2, lines, words, captive_mind --no-world: pass
- check_mind.py, test_hollow_saves.py, test_hollow_framework2.py: pass
- test_hollow_controls_fuzz.py --kind ganglion, FUZZ_SEED 90211: RED 3, all S4 (ECO._fail does not exist, 0 verbs to judge)
- the same with a stand-in ECO._fail, seeds 31337 and 4711 (N=200): RED 2: S4 still finds 0 verbs for the ganglion, so I-CARE is not judged there; every other section ok
- test_hollow_economy.py: RED 1: suite time 3.27 s against 3 s on a loaded machine; not rerun timed, not compared with the base
- own probes p1, p2, p3, p4, junk_msgs in runs/d5-ganglion/verify: see findings
- test_hollow_floor2, castes2, balance, kind --world, any whole world: NOT RUN: the suites are not in factory-next; no world run was made

## Notes
Server and mind lens only; client and pictures not judged. My floor probe is no replacement for test_hollow_floor2. needs.md 8 is not the whole fault: even with ECO._fail back, S4 finds no ganglion verb (0 to judge); I did not trace why. A woman can be put into a grounded knot (usable() is True); she only sits there until a Wright restarts it, so I list it here, not as a finding. The probe scripts are kept in runs/d5-ganglion/verify; logs in runs/d5-ganglion-v/logs.
