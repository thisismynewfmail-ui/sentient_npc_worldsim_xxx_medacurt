# WP-D5.3 murmur: report after the repair

Branch fp/d5-murmur, live=True, with factory-next edca05be merged in. Logs: runs/d5-murmur/logs. Pictures: out/d5-murmur/rep_gal2 (review.md read and ticked there), rep_gal3 (the same after the last merge),
rep_people, r_states, r_fit, r_moods, r_look.

## The verdicts' findings
All confirmed; none was wrong. Server: 1 settling hour, 2 row, 3 ambient record, 4 blame, 5 words, 6 water. Client: 1 plinth, 2 hood and arms, 3 switched off, 4 lights, 5 eased panel, 6 light hue, 7 movements, 8 horn over the
face, 9 cuffs, 10 look, 11 review. What was done to each: repair_report.json, notes.

## Proof
- verify/mutate.py: nine guards turned off one by one in a copy; the kind's own checks go red each time.
- check_fit.py (speak, struggle, panic, listen, sag, silence; 1.50, 1.67, 1.92 m; four outfits): before 12.6 cm deep in her shins and 226 cm2 through the skirt; after 0 failures. Hands within 1.8 cm of the pads, soles within
  4.5 cm of the step (0.04 above it at 1.50 m, 0.03 into its rail at 1.92 m). Her back does not touch while she speaks: she leans to the horn, 8 to 10 cm off the shell.
- run.py --kind murmur: all ok. 13,886 triangles near (14,000), far 32 %, no allocation of its own, switched off its lights go down.

## Green on this head
panel, panel_kind --kind murmur, lines, words, economy, econz, devices, shaders, biomech, decks, holds, standins, saves, site2, panel_client, body_devices, work_devices, factory_client, minds2, captive_mind, people --no-browser;
check_pose, check_mind; both galleries, no gate failed. castes2 --kind murmur --unit with fp/wp23 merged in an export: before the last merge.

## Red
- kind --kind murmur: 3, every seed (5 seeds), all the runner's: U5 twice (a field name taken for an effect, needs 9), U-W once (two will flags, needs 8).
- registry (1) and cantor2 purity (1): shared code, kindspec imports life.mind for any row with mind events (needs 7).
- cantor2 F2 (1), growth "a non-live kind" (1), chores section K (2), creative I-ALARM (1): the suites do not reckon with this kind being live (needs 6). Green on factory-next.
- ground days (2), growth (8 more): the same on factory-next. controls_fuzz --kinds murmur (3): S4 stops at the missing economy._fail, as on factory-next with the test kinds; I-CARE has nothing to judge.

## Not run
- test_hollow_kind.py --world: named in the help, but the parser refuses it. No session of the real game has been played with this kind.
- floor2 and balance: on no branch I could find.

## Weak points
- The pale slab under and beside the seat is the anchor's own terrain block. It is to go with kitc's `bare` flag, which is not in factory-next.
- At 70 m the beacons are faint; at 30 m by night the plinth is lost.
- Bone covers about 27 % of the machine's pixels in the sketch (aim 10 to 15).
- A Wright stands about 1.8 m from the nearest point of the horn, so the service is watched, not worked at arm's length.
- 'Load 1.00 AT THE LIMIT' for ordinary speech comes from the shared load formula.

# After repair 2 (head fac66f9b; factory-next has not moved since edca05be)

All four findings of the re-verdict were confirmed (its probes mp1 and mp2 gave its numbers before the change) and repaired.
1. Eased out of the world: `let_be()` is the one way nothing is asked of her, for ease() and bg(). mp2 after: hoarse 0.007 and st.ph 0 stay, restless 0, no note, no ask. A rest given to her still gives her voice back.
2. Far lights: from the tile (who sits there, st.on, st.say), never from a sleeping model. Measured in the renderer at 96 m, tier 2, before -> after: silent, empty and switched off 0.80/0.62 -> 0.11/0.09, 0.11/0.09, 0/0; speaking 0.74/0.55, half a voice 0.63/0.48. Pictures: out/d5-murmur/far_old, far_new.
3. Her stop: bar 'worn' at hoarse 0.6, read by ledger, light, panel, ambient record and blame. The player may rest a worn voice.
4. `describe`: the horn low by her left hand.
Found beside them: past her session's end (at most half a game hour until she is moved) ease() put the light out and work() lit it again every second, and the panel went on with "She reads the script". Bar 'done' now covers panel, light, ambient record and wear.
The ledger alone still counts her place then, as it does (with its power) for every kind; with the bar in the ledger too, the runner's U-E (calm at its rate) went red.

Proof: tests/kinds/murmur.py let_be, worn, far_lights (17 new checks); verify/mutate2.py 9 of 9 RED, verify/mutate.py 9 of 9 RED.
Suites: the reds are those listed above under Red, line for line, for cantor2, growth, chores and creative (compared with the logs of the last round); ground was not rerun. Gallery: out/d5-murmur/rep2_gal, rc 0; murmur.png and panel_murmur.png read, its review.md not ticked (the model's shape did not change).
Weak: at 96 m the far lights are hardly to be seen in the picture; there the numbers are the proof.
