# WP-D1.5 galley: server and mind verdict: FAIL

FAIL. First to repair in the Galley's own files: her mind ignoring her shipped oar, the eased or ended woman still rowing, rest out of the world, the grease wording. Needing other owners: the slack doors, the panel's reach, the registry's expectations. Not checked by me: a real game session (the runner has no --world here; no save file reloaded in a real world), test_hollow_floor2 and test_hollow_castes2 (not in this tree), the unseen chore hand (chores.py absent), test_hive_gen2, two Galleys in one hive. Also seen: a rumour of the doors starts only if a rower is in the world when the sap crosses 0.25 (none with an unwatched crew). My logs are in runs/d1-galley-v/logs, shared with the client verifier.

## Findings

1. **bug** A woman whose oar is shipped still rows and fights in her mind. The mode scores never look at her own oar, so she 'pulls her oar to the drum' or 'holds her oar back' with the oar lying along the keel, and shouts 'You can have my arms when I'm done with them', 'If I drag, the doors drag. Burn me, then.' The same holds after the player has prised her crown off, and for an oar that slid home when she was spent.
   - Evidence: verify/probe1.py Emodes: 6 women, shipall, 300 s: work 632, resist 510, hum 328 of 1800. probe3.py Modes: panel word 'pulling her oar to the drum' 61 and 'holding her oar back' 52 of 180 readings with the oar shipped. probe3.py Bare (crown off): 'holding her oar back' 75 of 200. dev_galley.py scores(): row and resist drop to -1 only when the whole crank is off. The reverse happens too: mode slump ('slumped over her shipped oar', 'The oar's in. Let it lie.') 88 of 800 readings with the oar still out (probe1 Emodes2).
   - Fix: Give scores() her own place (for example a flag set in tick/feel on cm: her place's ship/bare/limp). Shipped or bare: row, resist -> -1; slump or a rest mode, whisper and sing take over; sing's word must not say 'the stroke' for her. Slump with the oar out needs neutral words and lines. Clear ah['resist'] when the oar is in. Add a check over 300 s after ship and after crown.

2. **bug** When her session has ended and the framework eases her, nothing is asked of her body, but the ledger goes on taking sap from her at the full rate, and the tile and the panel show a full stroke. It lasts until the bound lets her go (up to half a game hour), in and out of the world.
   - Evidence: probe2.py C: end_t past: strain moved 0.0 in 8 s, rate 0.055, sr 24, word 'She pulls clean on the drum.', toll 0.54, sap made 0.0121. Cout (out of the world): strain 0, rate 0.0501, sr 22. eco_units leaves out only o['failing']. LESSON 111: eased = draws nothing.
   - Fix: One helper for 'she is not worked now' (ah['ease'], or ah['sdone'] / the mirror's taken.sdone or end_t passed), read by pull(), Crew, eco_units, _bench, _word and tile. Check: after end_t the rate, sr and pull are 0, near and far.

3. **bug** Under the vital floor's ease the tile and panel still show the failing woman at full stroke beside 'eased' (the ledger is right here).
   - Evidence: probe3.py Fl, blood at 0.64: ease 'blood', rate 0.0, but sr 24, pull 1.0, toll 0.54, 'She pulls clean on the drum.'. The client verifier reports the same fault.
   - Fix: The same helper as above; the note says the hull is sparing her.

4. **bug** Near and far are not one life for a place at rest. An oar that slid home while she was in the world stays home for as long as she is out of it, and she gets no strength back; a woman unconscious when she left stays limp and gives nothing for the whole absence.
   - Evidence: probe2.py A, 4 game hours: watched, energy 0.07 -> 0.306 (rows again at 0.35); unwatched, 0.072, still 'spent', rate 0. probe2.py B: limp stays True, strain 0.0026 against her neighbour's 0.238. bg() returns without doing anything when load is 0; catch_up() only takes energy away. LESSON 95.
   - Fix: In bg/catch_up credit the rested time by doze's rule (closed form from the time the oar went in) and let the oar come back at RISE; decide what limp means out of the world and clear it after a bounded time. Check it against a watched twin.

5. **bug** The panel cannot be opened from the machine's own service stand, nor from beside the last bench. The anchor is bench 0 at the bow and the panel opens within 7 m of it; the hull is longer. A player standing at the woman on bench 7 is told to come closer, and test_hollow_creative.py, green on the base, is red with the Galley live. The builder's report does not name this regression.
   - Evidence: probe4.py: own stand 8.1 m, not opened; beside bench 7 8.0 m, not opened; benches 0-6 open. test_hollow_creative.py: base exit 0; branch exit 1 in 3 of 3 runs with 3 failures ('a device of the hive whose panel offers a sabotage', two I-ALARM creative lines, the second 'freed through the galley's panel (stale)' after 'no panel of this device open'). I traced the stale one to the distance; the other two are probably the same cause, not proven. The model's pick boxes reach the stern, so the click is accepted by the browser and refused by the server.
   - Fix: Another owner's files: a console cell at the stern (hive['consoles'] / by_console), or panel._near measured to the nearest cell of the machine's footprint or seats; or the anchor and stand moved in hive2/deck3.py. Put it in needs.md, and do not count the Galley done until the creative suite is green.

6. **bug** The main payoff does not exist in the game: at low sap no seal-door goes slack, while the panel, the action's answer, the rowers and the docs all say the doors can be forced.
   - Evidence: from_main/repro_slack.py rerun: 600 s at sap 0.0, 10 sap doors, hive['doors'] empty. Texts: 'force any seal-door' (doorw), 'For about an hour a shoulder will force any seal-door in the hive' (clue), 'Far off, all through the hive, doors sigh' (DONE), docs table 'any seal-door can be forced'. Reported honestly by the builder (needs.md item 0).
   - Fix: Owner of the economy or manager: sap < 0.25 sets slack on every sap door, sap back up takes it off (not where a door fell). Until it is merged the wave scenario sabotage:galley:relief:5 cannot pass.

7. **bug** live=True although the definition of done does not hold: the panel's CPU budget fails and the registry suite is red with the kind live.
   - Evidence: test_hollow_panel.py --kind galley: held tab 0.338 ms; test_hollow_panel_kind.py: 0.327 ms, limit 0.3 (the only failure in each). test_hollow_registry.py: 2 failures on the branch, 0 on the base (the CROWNED equality; kindspec importing life.mind for a live row's events). cantor2's purity check is red on the branch only. The registry and purity faults lie in other owners' files (needs.md 2 and 3).
   - Fix: Bring the kind's part of the held tab down (or get the limit settled with the panel's owner); the coordinator routes needs.md 2 and 3. Either set live=False until these are green or have the coordinator record the exception.

8. **boundary** 'Grease her gasket' as a button on a held woman, answered by 'Tallow, worked round the lip of the gasket', where the gasket is a ring of living flesh a shaft moves in. 'Her gasket', greased flesh and a lip read as a genital innuendo. The verb is the builder's own; it is not in the design's table.
   - Evidence: dev_galley.py:809 label; klines/galley.py:180 DONE; docs/hollow-kinds/galley.md:29 and :63 ('her hands, her gasket, her crown'). decisions.md boundary 1 and the ban on such forms and texts.
   - Fix: Name the machine, not her, and leave flesh out of it: 'Grease the oarlock'; answer: 'Tallow, worked into the oarlock. The oar runs quieter.'; docs 'her hands, the oarlock, her crown'. Consider 'sockets of sinew' for 'gaskets of flesh' in describe, the persona and the docs.

9. **minor** Greasing changes nothing the panel shows: the real load falls by a tenth and 'Load on her' stays as it was. The care verb looks dead.
   - Evidence: probe1.py F: rate 0.684 before and after, load 0.778 -> 0.700. _bench's rate leaves out GREASE_K (and what she holds back).
   - Fix: Multiply the rate by GREASE_K when greased (it can only fall), and make the reading say it.

10. **minor** Junk in a saved place record raises an error every tick instead of healing, and her procedure stops while the crank goes on being credited.
   - Evidence: probe2.py Junksave: proc.s = [None, 3] -> AttributeError in tick (dev_galley.py:317); proc.s = {} -> AttributeError in place() (line 74), sr 24 all the while; ev = 5 -> TypeError (line 317). LESSON 74.
   - Fix: place() checks that s is a list and the entry a dict (else a fresh one), and that ev is a list; ship only one of the known words.

11. **minor** Texts say eight whatever the crew: one rower's oar brought in answers 'Eight oars come home, one after another', and the log 'Eight oars withdrawn'.
   - Evidence: probe2.py Texts (1 rower). klines DONE and LOG shipall.
   - Fix: 'Every oar comes home, one after another'; 'All oars withdrawn. Cause not found.'

## Checked and right

- owncheck CLEAN, 7 files; no .pyc in the diff; all 18 commits signed
- Kind runner green with two seeds (593307502 and FUZZ_SEED=31337); G4 (17.9, 12, men, pregnant) all refused
- Sap per rower by tone, grip, dial and will; energy and strain rates; bg closed form; the valve's crack, wait, open, hold and close; the F1 tags
- Uncouple, restart by a Wright only, override, dark deck and return: consistent state
- Release sequence in order; crown off and inert on every way out; body no worse
- Controls fuzz walks, I-PREFIX, I-OUT, U-EXP clean with three seeds; S4 on dark decks 1-3 clean when the missing economy._fail is supplied by my shim
- Junk panel messages: nothing raised, nobody freed, the dial unmoved (one 'ship' came through a junk slot number and was applied to the focused place: a care act)
- JSON round trip mid-valve and mid-ship carries on (stand-in only)
- Lines and persona read: adults, no sexual or reproductive text apart from the grease wording

## Suites

- test_hollow_kind --kind galley (2 seeds): PASS
- test_hollow_lines, words, captive_mind --no-world, minds2 --kind galley, holds, check_mind: PASS
- test_hollow_panel --kind galley: FAIL 1: held tab 0.338 ms > 0.3
- test_hollow_panel_kind --kind galley: FAIL 1: held tab 0.327 ms > 0.3
- test_hollow_registry: FAIL 2; base passes
- test_hollow_creative: FAIL 3 in 3 of 3 runs; base passes: new, unreported
- test_hollow_controls_fuzz --kind galley (FUZZ_SEED=90817): FAIL 1: S4, economy._fail missing (base too); walks pass
- same with my _fail shim, seeds 2024123 and 555 --full: PASS
- test_hollow_cantor2 --kind galley (timed): FAIL 4: purity (branch only); three timings, red on the base too
- test_hollow_safety: FAIL 5: three on the base too, two only with the Galley live
- test_hollow_economy: FAIL 1, run time 3.03 s > 3; base also over (6.18 s)
- test_hollow_background: FAIL, the same failing checks as on the base
- probe1-4 (runs/d1-galley/verify): the findings above
