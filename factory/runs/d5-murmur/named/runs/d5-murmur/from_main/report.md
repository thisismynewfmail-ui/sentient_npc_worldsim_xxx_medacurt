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

# After repair 3 (factory-next 90af7d5a merged)

1. The verdict's finding (her phrases end at the wall): confirmed, repaired. `_voice()` calls `D.wave(dev, WALL, 3, strength)` once a phrase, when the front reaches the wall end of the crown halls' vein; not for a silent or stopped horn, not through that vein cut. needs.md 3 closed.
2. The coordinator's look (from_main/coordinator_look.md, binding; it reached this machine after the verdict): the pointed violet hood is replaced by a broad fan of nine ribs, ash and bone; the almond plate behind her has square shoulders; the bell's mouth, throat and lip are seen;
   a drum of twelve staves keeps the voice on its way. Words, panel, page, pose and row name what is drawn.
   Not done as written there: "the finished piece leaves by the tray". The row makes calm, no goods; the voice leaves by the three veins and the deck's conduits (verdict 3 found that right).
3. Found on the way: repeated check_fit runs (it draws moments at random) showed the claws 2.2 cm in a fighting forearm; now eight of eight runs are clean.

Proof: 7 new own checks (`phrase_out`); verify/mutate3.py 7 of 7 RED, mutate2.py 9 of 9, mutate.py 9 of 9. run.py ALL OK: 6 draws, about 13,000 triangles, 0.0 bytes a frame.
Pictures: out/d5-murmur/r3/all (gallery, all sheets), r3/front.png (straight from the front at 3.4 and 8 m), r3/open (the shell lifted, the middle vein cut).

Green on the final head: the per-kind runner (171 ok, 0 failed, seeds 1 to 3), its scene in a real session (`--world`, 17 of 17: the first time this machine was played in the real game), and the suites in out/d5-murmur/r3/final.txt.
Red: cantor2 F2 (needs.md 6), cantor2 A12 twice (a timing bound, red on factory-next alone too), controls_fuzz S4 twice (its hive has no murmur, needs.md 10).

Said openly:
- `palette` is no longer declared. The gallery's hue gate failed with it (hue 119 to 131 against violet): what it measures at night is now the hall's green on pale bone, no longer the violet hood. The light itself is violet or gold, and an own check says so. Without a declaration the gate does not judge.
- `REACH["U-W"]` is a scene of this kind's own (needs.md 11). The mutant "silence 0.25 out of the world" passes U-W because a quieter woman also wears less; the own check "one voice out of the world" catches it.
Weak: from dead ahead the bell is seen edge-on, its mouth from any step to the side. By night at 30 m the machine is dim, at 70 m hardly seen. Bone is about 30 % of its pixels in the sketch (aim 10 to 15). The real hive still runs v1's beat, so calm, blame and chores were not seen in the real session.
