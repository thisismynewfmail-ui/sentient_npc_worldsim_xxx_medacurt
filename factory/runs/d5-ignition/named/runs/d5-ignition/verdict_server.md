# WP-D5.5 ignition, server and mind: FAIL

## 1. [bug] After her session's end the gallery goes on gathering from a woman still standing there, and the panel says so. The framework calls ease() from end_t until she is moved (up to HELD_BOUND), but only ah['ease'] and a heart over 130 are 'spared': eco_units still counts her, work() points her field up again each beat while ease() points it down.
* Evidence: verify/p1.py 'session over': 1 to 23 clock s past end_t: eco_units 0.9624, the pile rises 0.2838 to 0.3279, place tgt 0.52-0.55, gword 'gathering', exposure field 0.52-0.55, while the shown field falls 0.498 to 0.058. Strain does stop. dev_ignition.py spared(), eco_units(), work() step 2, vals(), exposure().
* Fix: Let spared() also say 'done' when her session is over (ah.sdone set or now >= end_t; taken.sdone/end_t out of the world) and have eco_units, work, vals and exposure go by it, with a word of its own on the panel. work() should also pass sm for a woman out of the world, so a failing one is not steered up. Add a check to tests/kinds/ignition.py.

## 2. [bug] A gallery stopped by the player's override is never put right while the player is about. The row's restart chore opens only on dev.st.slip >= 1, and override's effect `stop` sets proc.stopped, not slip. The own service() does not resume either. The other women stay standing at a dead machine.
* Evidence: verify/p2.py: override at place 1, a Wright in the hive: open chores ['service'], running False, still so 8 game hours later with the player near; only 3 gh after the player leaves does _unseen restart it. The same with fp/wp23 merged (verify/p4.py: ['service'], running False 3 gh later). `slip` does open 'restart'.
* Fix: Open `restart` on either cause, e.g. when: {any: [[slip >= 1, jam False, broken False], [dev.proc.stopped is True, jam False, broken False]]} (LESSON 42's form); restart() already clears both. Add a check: override, then the chore is open and a Wright restarts the belt.

## 3. [bug] The strong form of an endure line gives her closest a woman's pronoun: '{kin} would laugh herself sick at my damned hair.' {kin} is the first name of her husband first, then children, parents, siblings.
* Evidence: klines/ignition.py line 17; captive_mind._kin takes family.spouse first. verify/p7.py with a husband Tom: 'Tom would laugh herself sick at my damned hair.'
* Fix: Use no pronoun: '{kin} would laugh till it hurt at my damned hair. Hold on to that.'

## 4. [minor] Two gates of the definition of done (2.0 items 4 and 6: floor2 and castes2) are not in the builder's report, neither run nor listed as not run, though the coordinator notes ask for them in a scratch merge. floor2 is green; castes2 is red for this kind.
* Evidence: Scratch merges: fp/wp28 test_hollow_floor2 --kind ignition: rc 0, seed 90210. fp/wp23 test_hollow_castes2 --kind ignition --unit: rc 1, ignition/spark 'done by a wright of the hive (False)', 'closed when it is done', 'out of sight 1.0 game hours...'. The scene appears to meet the rule by writing proc.dark alone; with a deck really failed the chore works near and unseen (verify/p5.py: do True, pile 1.0 to 0, one bolt, deck lit).
* Fix: List both gates in report.md. Add a needs.md line for WP-23: the castes suite's spark scene must fail a deck in eco.power.failed, not only set dev.proc.dark (or it asks the kind's REACH['chore:spark']).

## 5. [minor] Junk in the saved places does not heal: place() writes into whatever dev.proc.s holds, so work, tick, bg and on_free raise on every call. The reading side (look) is safe.
* Evidence: verify/p1.py 'junk state': proc.s = 'abc', {} or [None, 3, {...}]: work TypeError/AttributeError; tick, bg, _ground and on_free raise too for the string and the dict. LESSON 74: junk in a save must heal, not raise every beat.
* Fix: In place(): replace a proc that is no dict, an s that is no list and an entry that is no dict by fresh ones before use.

## 6. [minor] With the inner ring broken the outer one sends the bolt, although the spire is the inner ring's body and the outer model draws neither spire nor bolt. The women start back and the log says 'The spire arced' with nothing to see.
* Evidence: verify/p7.py: inner broken, 0.6 drawn: one hollow_arc from the outer ring's anchor. rings() leaves out broken galleries; kind_ignition.js: `own` parts are the inner plan's only. Large transport hives only.
* Fix: Send no bolt while the ring that owns the spire is broken (keep the pending arc clear, log the spending without the spire), and refuse `spark` there too, or say on the page what stands in for the spire.

## 7. [minor] Some words name what is not so. The bolt is 'an arm's length' from her in the arc memory (row) and the persona, but the spire stands 2.83 m off (4 m in the outer ring). Thoughts and lines speak of company that may not be there. The module's first line says 'a hand of each on a globe' (both hands rest there); ORD in dev_ignition.py is unused.
* Evidence: kspec events.arc 'an arm's length from my face'; PERSONA 'an arm's length off'; THOUGHTS enter 'Three of them already, and not one is screaming', unrest 'She is stamping too', LINES enter 'the last one's for me': all are eligible for the first woman stood on an empty ring. LESSONS 72 and 125.
* Fix: Say 'a few steps from my face' / 'a few steps off'; word the company lines so they hold alone; correct the docstring; drop ORD.

## 8. [minor] The row is live with its own runner and the registry suite red (2.0 items 1 and 2). Neither can be mended in the seven files, but live=True was set against the letter of the rule.
* Evidence: test_hollow_kind: U-E red at seeds 1554161163, 11, 4242, 90210 (0.456 for 0.5, -8.7 to -8.8 %), the plan's own calm and unrest factors. test_hollow_registry: 1 red (kindspec loads life.mind), 0 on factory-next.
* Fix: Coordinator: route needs.md 2 (U-E against row rate x eco_units) and 3 (kindspec's import) and rerun both before the merge.

## Checked and right
* owncheck CLEAN, 7 files; 28 of 28 commits signed with both attribution lines; no model names in the seven files; base is factory-next edca05be
* Rate: x (0.6 + 0.4 calm) x (1 - 0.5 unrest), torque gate at 0.3, none for a grounded, racing or failing woman; nothing made in shed
* bg closed form: 1, 7 and 100 steps over 3 gh give the same strain and field; a game day out of the world in one step holds strain at 0.08 and lets all four go
* Leave, save round trip and return mid-session; end_t never moved by any verb
* Spire's rules: no spark with a heart over 130 or within 90 s, one bolt a spending, player's hand refused
* Random verb walks (12 seeds): strain, field and session never made worse; chains only in order; free only with the field under 0.05
* Creative mode: no alarm from ground, slip, chain1 or override
* 13 body profiles at 1x, 60x and 200x: nobody past the floor; hot counted twice as written
* Content boundaries: every server string and the page read; nothing sexual, no clothing taken, nothing wet, no harm by a player's verb; straps over the boots only
* Launch plan's town and time shown truly on the panel

## Suites
* test_hollow_kind --kind ignition, 4 seeds: RED: 136 ok, 1 failed (U-E), 1 skipped
* test_hollow_panel_kind --kind ignition, default and seeds 11, 4242: green
* minds2, lines, words, chores, captive_mind --no-world, creative, saves, framework2, check_mind: green
* test_hollow_floor2 --kind ignition (scratch merge of fp/wp28, seed 90210): green
* test_hollow_castes2 --kind ignition --unit (scratch merge of fp/wp23): RED: the 3 spark checks
* test_hollow_registry: 1 red; green on factory-next
* test_hollow_cantor2: 4 red: the same import, 3 timings; base not rerun by me
* test_hollow_economy: 1 red: its own running time (3.60 s of 3); base not rerun by me
* test_hollow_controls_fuzz, seeds 90210, 11, 4242: 1 red: S4 crashes on the missing economy._fail
* the same fuzz --full, seed 555, with _fail supplied by my shim: ALL OK, I-CARE included
* test_hollow_safety: 4 red; 3 of them on factory-next too, the fourth is 'each refusal is counted'
* test_hollow_background: 12 red against 11 on factory-next; the one more is a timing check (remote beat 22.5 ms of 16), not rerun in the timed lane
* test_hollow_ground, test_hollow_body_devices: NOT RUN by me
* test_hollow_kind --world: NOT RUN: no world half yet

## Notes
Read-only on the branch; the client and pictures were left to the other verifier. Probes are in runs/d5-ignition/verify. With the Cantor deciding, my I-CARE twins with a dark deck showed other captives worse after slip and chain4; a frame halt and a dynamo jam gave the same figures over 200 s with deck 3 dark, so I read it as the Cantor's shared answer to any sabotage (the fuzz suite lists that as pending), not this kind's. chain4 judged with the Cantor's decisions held: nobody worse with deck 1, 2 or 3 dark. needs.md 1 (launch and black start do not ask the spire) read, not re-tested.
