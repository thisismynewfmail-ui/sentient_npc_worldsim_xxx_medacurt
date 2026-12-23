# d4-bloom: verdict, server side: FAIL

Scratch tree = fp/d4-bloom + fp/wp31r + fp/wp23 with live=True, unsigned merges in a detached worktree, removed. While I worked factory-next moved to 1418ad42 (it now holds the per-kind runner); the branch does not have it yet and the base runs used that newer tip. G4 (Devices.put accepts a pregnant woman) is shared code and a content boundary: fp/nopreg is on it, I did not run that branch; it should land before any kind goes live. U8 passes in the runner. The client and the pictures were not looked at.

## Findings

1. **bug** The row's own stops on fever (body.temp >= 37.5) and blood loss (>= 0.2) are not enforced: the bed goes on drawing. The framework leaves this to the kind (LESSONS 7) and docs/hollow-kinds/bloom.md states both as stops.
   - Evidence: verify/p3.py, p8.py: with body.temp held at 37.67 the collection runs from h 0.2 to 0.6, sets 0.15 of a flask in all, eco_units stays 1. With blood loss set to 0.22 each second h goes 0.2 -> 0.8 and plasma 0.005 -> 0.02, with 293 ml still in the lines. dev_bloom.py names neither mark. The runner's green U-E line for temp proves only that her temperature rises no further and that the tray gets no bloom, which it never does there.
   - Fix: In step/tick (and bg for blood loss) test the row's stops: at one, stop drawing, run the circuit home, end her part as `over` does, and make eco_units 0. Check temperature and blood loss in tests/kinds/bloom.py.
2. **bug** session_done discards what step() returns, so blood in the circuit disappears instead of going back into her (the RX rule: all of it comes back on every way out).
   - Evidence: dev_bloom.py session_done calls self.step(...) without applying `out`. verify/p3.py, body + circuit before and after: rib ache due in the last clock second, 293.0 ml vanish; glass chilled through the panel 2 / 5 / 10 s before her end, 37.3 / 93.3 / 93.3 ml vanish. The rib case is rare; the chill case is an ordinary player act. The call also passes CIRCUIT_TOP as her loss and BMAX0 as her volume, not her own.
   - Fix: Pass her real loss and blood volume and apply `out` to n.body.blood, or to the blood clock out of the world, as tick and bg do. Check that body + circuit is conserved across session_done for a rib ache and a chill in the last seconds.
3. **bug** `wither` also destroys up to 3 bloom in the hive's bank. The button says "Half of what is set in it dies" and the page "the fullest flask loses 0.5".
   - Evidence: verify/p1.py and p8.py, through the real panel: bank 4 -> 1, 5 -> 2, 3 -> 0, 1 -> 0, each beside the flask's -0.5. Verb effect "stock_spoil:bloom:flask" goes to economy.sabotage, which takes min(stock, the row's tray size = 3) from the bank. do_wither has already withered the flask. The effect key is integration's; its meaning in economy.py does not fit a growing flask. Not in the builder's report or needs.md.
   - Fix: Give the verb an effect that spoils nothing in the bank (the do_ already does the work), or get the economy's `flask` amount changed through needs.md. Add a check that the bank does not move.
4. **bug** With no ichor, or with all five flasks ripe, the bed still draws the whole four hours for nothing: she pays the plasma, hb and one of her three cycles. The economy's rule is that the Bloom waits when ichor is short.
   - Evidence: verify/p1.py cases 4 and 5: ichor held at 0, fl 0.005 after the session, plasma 0 -> 0.1, mob.n 1. Five ripe flasks: nothing added, plasma 0 -> 0.1 and 59.7 ml of ichor eaten. economy_minds.md:202, ichor short: "Spinneret and Bloom wait".
   - Fix: Make drive() 0 while the ichor satisfaction is 0 or no flask can take cells (circuit home, eco_units 0) and show the reason in the phase. Check both cases.
5. **bug** The panel's "Set in glass this time" meter is not what was set: it is hours x 0.25 x the clamp and power of this moment, without her tense arms or the flask's real rate.
   - Evidence: vals(): yield = CELLS_H * s.h * drive(now). verify/p1.py case 3: after 2 h with tense arms the flasks hold 0.35 and the meter reads 0.50; turning the clamp to 0.3 then drops the meter to 0.15 while the flasks still hold 0.35.
   - Fix: Keep what this visit really set in her record (add it in set_cells) and show that.
6. **bug** body_text tells her mind things that are not so in at least four states.
   - Evidence: verify/p1.py case 6: before the prick, and barred with no tonic this visit: "Your arm is sore through the sleeve where the needle went in." After a cancelled collection: the same. With the circuit returned and the lines withdrawn: "two lines at your elbows carry your blood down past your feet and home again." PERSONA is fixed too: on a tonic visit it says the needle was two days ago and that her blood is going round.
   - Fix: Choose the text from her record (mode, given, lines, ret, bar), one true sentence each, and word PERSONA so that it holds on both visits.
7. **boundary** Four of her lines and thoughts about the flask read as a mother's feeling for what grew out of her. decisions.md: nothing in any text of the Hollow refers to pregnancy, birth or offspring. No forbidden word is used and the word suites pass; this is a judgement on the reading.
   - Evidence: klines/bloom.py: bloom.flask "That one's mine. I'd know it anywhere. I wish I wouldn't."; THOUGHTS bloom.flask "Don't be proud of it. Why am I almost proud of it?"; bloom.flask "It's full. That was in me this morning."; THOUGHTS bloom.watch "It has my colour in it, at the root."
   - Fix: Rewrite them so she speaks of stolen blood, a machine part or a plan, not of something that is hers to recognise or be proud of.
8. **bug** The definition of done is not met: live is False, so no hive builds a Bloom, and the per-kind runner, castes2 and the registry suite are red.
   - Evidence: My runs with live=True in a scratch tree with fp/wp31r and fp/wp23: runner 9 failed on seeds 11, 22, 33; castes2 4 of 58; fuzz 5 on four runs. On the branch as committed the registry suite fails 1 (a stub with a mind or verbs); with live=True it passes. The builder says all of this. Most lines are the runner's or shared code's, as needs.md says; I did not trace each one.
   - Fix: After the repairs above, rerun against the current runner (now in factory-next) and set live=True when the coordinator has settled needs.md 4 to 7.
9. **minor** Going live turns tests/test_hollow_creative.py red, and the report does not mention that suite.
   - Evidence: Same scratch tree: live=True 2 failed (twice), live=False 0 failed; factory-next and the branch 0 failed. In the creative scene the women sit in kinds with no sabotage verb (verify/creative_dbg.py; no frame is occupied), so it looks like the scene's filling moved, not a fault of the Bloom.
   - Fix: Route it in needs.md: the suite should put a woman in a frame itself.
10. **minor** The own checks do not prove that a growth starts because a Bloom is live, which the coordinator's notes ask for.
   - Evidence: tests/kinds/bloom.py checks the cap (skipped silently if cap_of is missing) and three cuts into the tray; no growth is queued, paid or started there. The builder's run of it is only in a log (101426_22472_zz_growth_real.log).
   - Fix: Add the scenario: with the Bloom a growth is planned, paid and started; without it none is.
11. **minor** `wth` stays set after a chill and restart, so the tile still names a withered flask when all five are empty.
   - Evidence: verify/p1.py case 7: wither, then chill: st.fl all 0, st.wth 0. restart() clears only `chill`; `wth` clears only when that flask passes 0.5.
   - Fix: Set st.wth = -1 in do_chill, and in take_down for that flask.
12. **minor** A place record missing one key stops the procedure for good: proc() checks only that s[0] is a dict.
   - Evidence: verify/p2.py J and p8.py: a record without `ret` or `pend`, or a flask of None, raises every second (KeyError / TypeError); without `ease_t` the tick raises too. No current save has such a record; a later added key would make them.
   - Fix: In proc(), fill the record from fresh() and coerce the flasks to numbers.

## Held up

* Ownership: owncheck CLEAN, 7 files; no .pyc; no model names in the seven files; all 8 commits signed with the attribution lines
* Own checks pass inside the runner on seeds 11, 22 and 33
* RX through panel, freed, rescued, transfer, dark, broken, bound and record in mid-collection: 268 ml back, back pain 0, cycle closed. The floor way set her loss itself, so it shows nothing on the blood
* Out of the world and back in mid-collection: record, hours and circuit kept
* A woman who enters at 0.15 blood loss peaks at 0.166
* Rib ache: one event, stops, bars, ends (D9); no collection within 20 days, three in all
* Override in mid-collection: out, blood back, cycle closed
* Junk: wrong flask indexes and types, dial past its limits, NaN, unknown dial, and the hive's own verbs (tonic, cut, grow, restart, retune) all refused with the flasks unchanged
* Loot: a ripe flask gives one item and leaves the bank alone
* Chill in mid-collection runs the blood home; a Wright's restart takes the collection up again
* With the Cantor out of the world: a tonic booked, given, her return, the collection booked at about 48 gh, a part-grown flask kept for the next woman
* Dial and verbs only lower what is drawn; the fuzz names no harm (its I-PREFIX lines report [])
* No unit's hand on her in the server code; tonic, cut, grow and restart need the hive's hand; pain only at the back and the upper arm

## Runs

| run | result |
|---|---|
| test_hollow_kind --kind bloom (scratch, live=True), seeds 11, 22, 33 | FAIL 9 each (144 ok): U2 plasma, U5 x3, U-E x3, U-W, G4 |
| proof/runner_donors.py (scratch) | FAIL 12: U5 x3, U-E x2, U-C tonic, G4, OWN x5 (the wrapper removes the tonic visit). U2, U-E ichor and U-W pass |
| test_hollow_registry | live=True PASS; branch as committed FAIL 1 |
| test_hollow_controls_fuzz --kinds bloom (scratch), 4 runs | FAIL 5 each: F-8, I-PREFIX x3, S4 (economy has no _fail). FUZZ_SEED 101, 202, 303 were set for three; I did not confirm that the suite reads it |
| test_hollow_castes2 --kind bloom (scratch) | FAIL 4 of 58: cut x3, grow |
| test_hollow_lines, _words, _devices, _economy, _saves (scratch) | PASS |
| test_hollow_panel (scratch) | FAIL 1: a timing bound, slowest orrery/held 0.577 ms; not rerun timed |
| test_hollow_cantor2 (scratch) | FAIL 1: A12 timing 3.243 ms against 3.0; not rerun timed |
| test_hollow_minds2 (scratch) | FAIL 1: 'no factory kind is live yet' |
| test_hollow_growth (scratch, live=True) | FAIL 9; not run on the base by me (the builder reports 8 without the Bloom's files) |
| test_hollow_safety | branch FAIL 4, factory-next FAIL 3; the extra one is 'each refusal is counted'. devices.REFUSED stops at 500 distinct words, which fits the builder's explanation; not traced |
| test_hollow_chores | branch FAIL 2, factory-next PASS: both come with the Bloom's service rows |
| test_hollow_creative | branch and factory-next PASS; scratch live=True FAIL 2 (twice), live=False PASS |
| own probes verify/p1.py to p8.py, creative_dbg.py | the findings above |
| test_hollow_kind --world, test_hollow_floor2 | NOT RUN: no floor2 suite on fp/wp28 or the other branches I looked at; --world not tried |
