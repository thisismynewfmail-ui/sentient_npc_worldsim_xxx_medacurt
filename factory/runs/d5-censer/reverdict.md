# d5-censer: re-verdict, round 2 (689b8ed7)

**FAIL**

## Findings
- **bug**: Server finding 3 is only partly fixed: a woman who leaves the world while under the haze never gets her fear back, and the loss compounds with every absence. This happens whenever the player walks more than 104 m away during a breath. The page and docstring say all of it leaves as the haze does.
  - Evidence: dev_censer.py settle_on: for a woman not in mgr.active, 'elif now - eyes[nid][3] > LAST_S: del eyes[nid]' throws away her raw fear after 60 s, while her saved record keeps the dulled value (npcs.activate does not touch emotions). Bench, runs/d5-censer/verify/rv2_away.py: four absences mid-breath, air clear each time, fear 1.0 -> 0.7, 0.49, 0.343, 0.24, eyes empty. Real session, verify/rv2_world_away.py, through mgr.release and mgr.activate: her own fear 0.919, lensed 0.643; after 400 s away and 400 s back with hz 0.0 it is still 0.643. Back within 60 s it is restored (1.0 after 20 s). tests/kinds/censer.py has no case for leaving the world.
  - Fix: Keep her eyes entry while she is out of the world but alive in mgr.index, and give it back on the first beat she is active again (haze_on with g 0 when she is out of reach or the air is clear). Drop it only when she is dead or gone from the index. Add checks: leave mid-breath for longer than 60 s and return to clear air -> her own fear; several absences -> no compounding.
- **minor**: Client finding 8 is only partly fixed. The repair report says the root has lights that stay when the machine is capped, but in play a cap also sets st.on false, and those lights then fall to a quarter. At 30 m by night a capped Censer shows no state light.
  - Evidence: kind_censer.js hang(): N[9] = 0 when st.on is false; ember(): lit = (0.25 + 0.75 * N[9]) * glowK; shine(): the root's glow goes to 0.8 * lit. My sheet with cap 1, on 0 (out/d5-censer-rv2/capcrack/censer.png cell 7, enlarged top right in out/d5-censer-rv2/crops.png): a black body with faint bone lines and no visible light at the root. With the machine working it reads well at 30 m.
  - Fix: Drive the root's glow and its beacon by the hive's power alone when st.cap is set, for instance full strength while capped with pw > 0. Leave the rule for a machine without power, or switched off without a cap, as the devkit gate wants it. Look at the capped 30 m night cell with on 0.

## Checked and in order
- All 7 repair commits are signed and carry the attribution; owncheck CLEAN (6 files).
- Server 1, 2, 7: from_spec, PERSONA / PAINS, page title, no _how; the registry suite is green.
- Server 3 with her in the world: over 600 s of the real mind's decay plus 12 random frights and calmings, 6 seeds, 4 breaths each, final fear equals the capped control within 0.0001; also after a JSON round trip mid-run, a walk out, a break, a cap and a power cut. Real hangs are at least 25.8 m apart, so two lenses never overlap.
- Server 4: eats resin 0.0; the hive's target fits its cap (own check). Server 5: refill and resin lines pass; the calm line's check expects a steady rate from an event-made line, the runner owner's point. Server 6: entries last 60 s at most after a 100 s and a 1200 s step.
- Client 1, 2: 0.0 bytes a frame with haze; 10 draws and 13846 / 13916 / 12424 triangles at the shelf_s, shelf_n and pens hangs; capped and cracked 13794 / 13268.
- Client 3: my own Node run over three breaths: 228 births, all within 0.44 m of the axis, a few seconds of births after each end and none later; purged haze is out of sight within about 20 s; a second breath, a cap and a power cut behave.
- Client 4, 6, 7, 9, 10: the spine is closed on its cord; the console is a root with a cage of ribs and one leaning trunk; one uneven forked vein; the haze fades by distance from 34 to 46 m; lever, cord and ribs move and the lines match what is drawn.
- Client 5: cfg {} and the first moved slider give the same haze and light hue.
- Client 11: vertices of the built machine against a real medium hive's cells: the cord is clear in all three halls. In the pens a cage rib and the skirt reach 0.29 m into the wall beside the console, as declared.
- Content boundaries: nothing found in the diff, words, page or pictures. No player verb starts a breath or thickens the haze; minors, the faint and the sedated are still spared.

## Tests
- test_hollow_kind --kind censer, default seed and seeds 1-3: RED, 1 line: 120 ok, 1 failed (U-E calm), as reported
- devkit client gate: as committed, pens, shelf_n, capped/cracked: PASS
- devices gallery: all sheets as committed; device sheet for pens, shelf_n, capped/cracked, console close: PASS, exit 0; read all but the shelf_n and empty-panel sheets
- registry, words, lines, devices, chores, panel, shaders, panel_client, standins, biomech, factory_client, framework2, people, minds2, route, decks, site2, tools, panel_math, creative, economy (timed), check_mind: PASS
- test_hollow_safety: RED, 4 lines; 3 the same on factory-next edca05b, 'each refusal is counted' comes with the Censer live, as reported
- test_hollow_holds, test_hollow_background: RED on factory-next too: holds the same line; background the same sections, timing lines vary with load
- test_hollow_controls_fuzz --kinds censer: RED: economy._fail does not exist; PASS with verify/fuzz_failed.py standing in for it
- test_hollow_panel_kind --kind censer: RED: 'purge never offered', its scenes have no haze; the per-kind runner proves purge. This suite is not named in the repair report, only its devkit twin
- verify/world.py, real session: PASS: a breath, sedation 0.35, panel messages, no errors
- verify/rv2_away.py, verify/rv2_world_away.py: FAIL: her fear stays cut (finding 1)

## Notes
15 of the 18 first-round findings are fixed; server 3 and client 8 are partly fixed, and server 5 is fixed except the calm line, which needs the runner's owner. Not counted as findings: a damaged record remade with an almost empty glass has no low_t, so unseen Wrights refill it only after its next breath; another device's sedate() can land on the haze's own entry and be overwritten at the next beat. The capped and other hall pictures come from a scratch copy with only H0, demo, view and detail changed. Not judged: sound by ear, the hall's own light in the running game. Pictures are in /tmp/claude-0/s/700943689241/scratchpad/factory/out/d5-censer-rv2.
