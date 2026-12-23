# WP-D2.4 orchard, server side: FAIL

Server side only. Seven bugs, three minor; no boundary finding. All suite failures but the tone check belong to files of other packages. Definition of done, open: 1 (registry line, not its own), 2 --world and 4 floor2 (no suite yet), 5 (minds2, the suite's). The real-time floor of the dev_<key>.py row of 2.0 is not met. The page says nothing a player does slows her, while closing the valve stops her mending: CONTROLS has the same sentence, so not counted, but the page should say it. Probes: /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-orchard/verify/probe1.py to probe6.py, run from a tree that has fp/wp31r merged; logs under /tmp/claude-0/s/700943689241/scratchpad/factory/runs/d2-orchard-v/logs.

## Findings

1. **bug** Freeing a woman raises the hive's alarm by 0.70 instead of the designed 0.35 (and tells the Masks 'freed' twice). At 0.70 one release here is a far bigger alert than at any other machine.
   - Evidence: dev_orchard.py line 608 (Verb 'free'): alarm=Alarm(now=0.35, why='freed') on top of manager.on_freed's own 0.35 (FREED_ALARM). verify/probe3.py, the release through the panel: orchard 0.0 -> 0.70, cradle and frame 0.0 -> 0.35. Handbook 02_panel.md trap 14 names exactly this; of the kinds' branches I could grep, only the Orchard has it. CONTROLS 4.2.6: 'freed +0.35'.
   - Fix: Drop alarm=... from the 'free' verb. Add an own check: after bed.release(her) the hive's alarm is 0.35.
2. **bug** The bone of a woman lying here out of the world never grows back; in the world it does. Near and far lives differ, and she does worse than in a plain niche. Leached women from the cocoon are sent here (economy_minds.md row 'cocoon': v2 -> orchard, cradle).
   - Evidence: verify/probe1.py, 18 game hours from bone 0.70: in the world 0.7375, out of the world 0.7000; dev_cradle.drift with OUT gives 0.7375. The row has med_drift=True, so the framework leaves her med alone, and after() drifts only recovery.rates. The cradle adds OUT['bone'] itself (IN_CRADLE). With WP-28 the same call also freezes a dose-less titre (the cradle's IN_CRADLE_V2 carries it).
   - Fix: In bg only (in the world Body.tick moves the bone and mirror copies it) also drift {'bone': OUT['bone']} over h; when WP-28 is in, titre at OUT['titre'] in tick, ease and bg too. Add an own check that near equals far for a leached woman.
3. **bug** The event 'warm' comes to women who were warm already and hardly ever to one the couch warms. Its line ('Oh. That's my feet...', 'The couch has got warmer. Was that you, or it?') and its feeling ('the couch is warm all the way through') have no cause. A feverish woman who is cooling gets it as well.
   - Evidence: tick(): b.temp >= 37.0 and every 300 s. The dial ends at 36.9 and a cold body only nears 37.0 from below. verify/probe4.py, seeds 1 to 6, 20 game hours: women put in at normal temperature get it at hour 0.0 and every 6 h; women put in at 34.5 C never get it on seeds 2, 3, 4 and 6, at 0.9 h on seed 1 and 2.5 h on seed 5. verify/probe2.py: at 38.9 C, cooling, she gets it. The builder's REACH reaches it only by setting temp=37.1. Turning the dial up gives no word at all.
   - Fix: Raise it from the cause: once when her core, having been under the couch's dial in this stay, comes up to it, and once when the dial over her is turned up (a flag set there and read in tick). Not for a woman who came in warm or with a fever. Let REACH bring it on with a cold woman.
4. **bug** 'Whole enough' looks only at plasma, red cells and clotting, but the row's exit also asks hunger < 0.3, thirst < 0.3 and energy > 0.6. An exhausted woman is told she is well, the panel says the hive will come for her now, and the event 'mended' leaves the memory 'The tree made me strong again'. Women sent here for food, water, cold or exhaustion have no deficit, so all of them get it at one hour.
   - Evidence: verify/probe3.py: put in with hunger 0.95, thirst 0.9, 34.0 C, energy 0.05 and no deficits; at 1.1 h energy is 0.12: events include 'mended', whole 'now', why 'Whole enough to be used. The hive will come for her.', body_text 'You feel well. You have not felt this well in days...'. At +0.06 net an hour the exit's 0.6 is about 8 hours off. The docs page promises that 'Whole enough for' counts it down in plain figures. The same lack is read by scores(), feel() and body_text().
   - Fix: Let left_h take the body (or the index's body when she is out of the world) and count hunger, thirst and energy to the exit's marks at their own rates; read WHOLE and the body marks from ROW['exit']. Use it for 'well', whole, why, and one shared 'lack' for scores, feel and body_text, with words for exhausted, hungry and cold.
5. **bug** No floor in real seconds on any event: at 60x she chatters without end. The template (2.0, 'real-time floors on chatty events, proven at 60x'), 01_server.md and LESSONS 67 ask for it, and no check proves it.
   - Evidence: every(ah, ...) counts clock seconds only (sealed 40, drip 200/260, warm 300). verify/probe5.py, six women with the drip at full: at 60x 12 to 21 lines a woman in 20 real seconds, 48 'drip' and 24 'warm' events; at 1x about 90 lines in 1,200 real seconds.
   - Fix: Add a floor of 20 to 40 real seconds per event in n.ahold_rt (01_server.md's word(), 04_mind.md's _ready) to drip, sealed and warm. Own check at scale 60.
6. **bug** Junk in a save does not heal: the hooks raise on every tick and beat, and the women on the couches get no care from then on. LESSONS 74: 'junk in a save must heal, not raise every beat'.
   - Evidence: verify/probe1.py 'junk': proc.s = [None]*6 or 'x', proc = 'x' or None: AttributeError in begin()/place(), 360 times in 120 clock s, still broken at the end. proc.s entries with text, None or NaN in h, ml, tx, txh, or missing keys: TypeError/KeyError in no_unit(), share(), after(), vals(). pend = 'x', shown = 'x', shown.dr = ['x']*6: work() raises every beat. look() also copies the junk over its defaults.
   - Fix: One cleaning function used by place() and look(): make proc a dict and s a list of dicts, fill missing keys from FRESH, pass numbers through f_ and clamp them (h, ml 0..CAP_ML, txh 0..TX_H, r 0..1), bools and tx through bool/int. In work() replace a pend that is no dict; in moved() treat non-numbers as changed and replace a shown that is no dict. Own check over these cases.
7. **bug** With WP-28 merged her muscle tone no longer falls here at all, and the kind's own check goes red. WP-28's interface is out and says this rule in so many words.
   - Evidence: Scratch tree: factory-next + orchard + wp31r + wp23 + wp28: 'FAIL OWN tone falls 0.10 a day at the hive's drip: got 0, want 0.1' on seeds 101 and 202; tone stays 1.0 over 18 h near and far. kindspec.tone_day returns 0 for a row whose med names 'tone', and drift's _tone obeys it.
   - Fix: Take 'tone' out of the row's med (recovery.rates.tone stays). Tried in that scratch tree: the own check and U2 pass on seeds 101 and 5. Check it without WP-28 as well.
8. **minor** Pouring food into the root is a bargain at any food's price: every food is worth 0.5 gel. A Drip Flask taken from this same tree (0.2 gel + 0.3 water) poured back gives 0.5: a loop that makes gel. The food is the first by name, whatever it is, and the player is not told which was taken.
   - Evidence: do_pour: +0.5 for any key, sorted(_food_keys)[0]. verify/probe2.py: dripflask, then pour: fruit +0.5. The Palate's rule is 0.04 a nutrition point (bread 6: 0.24).
   - Fix: Gel by the food's nutrition at the Palate's 0.04, a Drip Flask never more than the 0.2 it cost; name the food in the answer; take the plainest food, not the first by letter.
9. **minor** With the crown empty and gel owed, everything still drips at the hive's rate and nothing says from where. The panel shows six empty fruits, 'Nothing climbs' and full drips at once. That care is never short is right; the picture and the words do not explain it.
   - Evidence: verify/probe3.py 'empty crown': fr 0.0, trunk 'dry', fruits all 0.0, sap edge dn 1.0, rate 75 ml, drip6 0.7 each.
   - Fix: Say it where it shows (the 'why' note or the trunk lamp: the hive feeds the lines from its own store and books the debt), and on the page.
10. **minor** The hive's setting again of a forgotten valve or line, a promise of the page, is not proven: the own check headed 'a line shut and forgotten is set again; one watched is not' tests only the second half.
   - Evidence: tests/kinds/orchard.py, last block. The mechanism does work: verify/probe3.py with a Drone in the hive, away 1.3 h: shut False again (without a Drone it stays shut).
   - Fix: Add the missing half: bed.unit('drone'), close, bed.away(), 1.3 h, the valve is open.

## Checked and right

- owncheck CLEAN, seven files; all 11 commits signed; no tracked .pyc touched
- Rates against economy_minds.md 8.3 and integration row 18: hb 0.18, plt 0.5, plasma 0.75 a day, unit 0.07 hb and 0.03 plasma, hush and calls still; one unit a stay, gate hb > 0.15 or plasma > 0.4, bank >= 5
- One step of a game day against 7, 50 and 1200 steps: plasma, hb, plt, tone, ml and fruit agree within 0.001 (bone is the exception reported)
- Close, ease out, free: order enforced, in and out of the world; a unit cut short by the valve stops; override offered
- Full, transfuse, dial, loot: offered and refused as CONTROLS 4.2.6 says; a second full and a transfusion before her type is tasted are refused; loot only above the care reserve (own check)
- Hidden player (creative): a release raises no alarm and no count
- 1,500 junk hdev_act messages: nothing raised, no error counted, no state changed
- The device record goes through JSON and back in the middle of a stay unchanged
- Every string read (row, lines, thoughts, persona, panel, logs, page) against decisions.md: no boundary crossed; adults, clothed, no lasting harm, forearm and back only; no player verb harms
- The time to 'whole' by the three deficits is right: said 5.74 h, took 6.0 h in half-hour steps
- Background and cantor2 timing, the builder's open question: near beat 5.03 ms with the kind live, 5.06 ms on factory-next in the same lane; cantor2's 3 ms line fails on factory-next too. No cost of this kind seen
- The split string hollow_ + where is still needed: the present wp31r runner reports U5 red without it

## Suites

| suite | result |
|---|---|
| test_hollow_kind.py --kind orchard, seeds 301, 7007 (factory-next + orchard + wp31r + wp23) | 138 ok, 2 failed, 2 skipped on both: only G4 'a pregnant woman is refused', the framework's doors (kitd, LESSONS 73) |
| the same with wp28 merged, seeds 101, 202 | 137 ok, 3 failed: G4 twice and the own tone check (finding 7) |
| test_hollow_controls_fuzz.py --kinds orchard, seeds 9091, 11001, 22002, 33003, 44004 | 1 FAIL each: S4 ECO._fail, the suite's (LESSONS 43) |
| test_hollow_panel.py --kind orchard, test_hollow_castes2.py --kind orchard --unit | PASS |
| test_hollow_lines.py, test_hollow_words.py, test_hollow_captive_mind.py --no-world, test_hollow_saves.py, test_hollow_body_devices.py, test_hollow_econz.py | PASS |
| test_hollow_holds.py | PASS on the branch; one line red in the scratch tree with other packages merged |
| test_hollow_registry.py | FAIL 1 line: recovery_for ignores gen (needs.md 1), not this package's file |
| test_hollow_chores.py | FAIL 2 lines with the kind live, 0 on factory-next (needs.md 2: the suite's assumption) |
| test_hollow_minds2.py | FAIL 1 line: 'no factory kind is live yet', the suite's assumption |
| test_hollow_safety.py | FAIL 4 lines; 3 on factory-next; the fourth is needs.md 9 |
| test_hollow_background.py | FAIL 11 lines with the kind, 12 on factory-next: nothing new |
| test_hollow_cantor2.py | FAIL 1 timing line with --kind orchard (3.06 ms, limit 3), 2 without --kind; factory-next FAIL 1 line |
| --world run, test_hollow_floor2.py | NOT RUN: neither exists on any branch here |
