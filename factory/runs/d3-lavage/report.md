# WP-D3.5 lavage (after repair 2, merged with factory-next 3076f61c)

All four findings of the second verdict were real and are fixed on fp/d3-lavage (36a3f0ef). The fixes were committed by the stopped agent; I reviewed them, merged the newest factory-next (3076f61c, no conflict) and tested again on that tree, with no further code change needed. The kind's own gates are green, including the real-session mode. Four shared suites are red: three with the same checks on factory-next itself, and the fuzz because its twin world offers this kind no verbs. The repository's device gallery draws an empty stage for every kind since the world became 192 blocks high (needs.md 11).

## Acceptance
- **test_hollow_kind.py --kind lavage**: PASS: 164 ok, 0 failed, 2 skipped (U-C: chores.py not in the game; U-S at her stop: judged a good done to her). G4, a pregnant woman refused, runs and passes
- **test_hollow_kind.py --world --kind lavage**: PASS, nothing failed; but the hive's beat there is still v1's and it has no ledger (WP-30), so lines, chores and growth stood still: unproven in a live hive
- **test_hollow_panel_kind.py --kind lavage**: PASS; I-CARE: 6 verbs against their twins, nobody worse
- **check_mind.py --kind lavage**: PASS, 0 failures; its 1 note is about murmur
- **devkit client gate**: PASS on a private copy of the tool (the original lacks web/js/kit and has the old world height): 12 draws / 29,864 triangles near, 13 / 29,932 jammed, 4 / 5,324 far
- **check_fit, 64 places on both lanes at 1.50, 1.67, 1.92 m**: No part of the machine touches a body on the way on, waiting or stepping aside. The tool still says FAIL at some mid-stride places: a skirt hem brushes the scales' edge or the lip (19 cm2 at most), and soles are 5-9 cm over the deck while she straddles or leaves the edge. The pillars were not measured again
- **mutations**: 7 of 7 red (run on the be88ae38 merge; the seven files have not changed since): last steps, pass past the last arch, short lane aside, height on, height aside, both levers
- **words, lines, holds, standins, captive_mind --no-world, devices, econz, panel_client, panel, saves, registry, kept, minds2, minds2 --kind lavage, factory_client, framework2, safety, logistics, creative, seams, nopreg, economy, background, shaders**: PASS on the merged tree
- **test_hollow_chores.py**: RED, 2 (ganglion's reach, the Hush Cradle's skirt); the same 2 on factory-next
- **test_hollow_people.py --no-browser**: RED, 40 (crowd figures against live ones, every kind); the same 40 lines on factory-next
- **test_hollow_cantor2.py**: RED, 1 (F2, names ganglion, murmur, yoke); the same on factory-next
- **test_hollow_controls_fuzz.py --kinds lavage**: RED, 2: its twin world offers this kind no verbs, so its I-CARE judged 0. On factory-next --kinds carousel fails with the same count, --kinds drover passes. The panel gate's I-CARE covers the lane
- **devices gallery**: As it stands: rc 0 but an empty stage. On a scratch copy with line 248 set to 192: no errors; device sheet and the hold panel read. The machine looks as before the merge; all clothed, dry. Other panel, fx and together sheets not opened
- **owncheck, signatures**: CLEAN, 7 files; every commit of the branch signed with both attribution lines; worktree clean

## Commits of repair 2
- e4951a83 Merge factory-next (ecde7dd)
- e7fea200 the row names every verb and effect its panel has
- 36a3f0ef a clear way onto the floor, soles on the ground, and the last steps count
- 8ac01459 Merge factory-next (90af7d5a)
- dc7ce5db the page says where they step aside; down all session, nothing is done to her
- 53b21c4b each arch thickens its vapour for the woman under it; no number made a frame
- dadee441 Merge factory-next (be88ae38), block 568
- cf8e4771 Merge factory-next (3076f61c)

## Deviations
Broad women of 1.92 m still brush the plates at the hall's pillars (7-8 cm; measured in repair 1): the hall leaves 1.0 m there. On the short lane all four now step aside to the left in single file. The coordinator's wish for a finished bundle (cloth, tag) leaving at the far end is not built: the lane handles no cloth and makes nothing; what leaves is the clean woman. The arches do work one after another as she passes (53b21c4b).

## Blocked
Nothing in the seven files. For others: tools/hollow_devices_gallery.mjs line 248 (H = 128, must be 192), which leaves every kind's pictures empty; the devkit's client and look tools (same height, web/js/kit not copied); panel_math._l_lavage still reads Heavy (0.60) at the hive's ordinary pace; cantor NOTE_KEYS lacks `washed`.

## Findings
FINDING 1 (she walks through the entry's lever): real. The lever now grows out of the bank before the first arch, on the short lane out of the first rib's root; service points moved with it; BODY_JS checks p = -0.9, -0.6, -0.3 too. FINDING 2 (height does not follow the ground): real. Height comes from the place she is at, in both languages; checked every 2 cm of the way. FINDING 3 (last steps lost between two beats): real. on_free runs the floor up to that moment; checked at 9 s and 20 s. FINDING 4 (short lane aside onto the Lull Censer's console): real. All four step to the left; a check builds small, medium and large hives (seed 77) and finds all 32 places open and nobody else's. ROW: every entry of rows_missing.txt for lavage is in the row. ROUTED: needs.md 11-13 are new; 2, 3, 7 and 8 no longer show. Private tools: out/d3-lavage/client and out/d3-lavage/rep2/look; pictures: out/d3-lavage/r9.

Repair 1's own findings: repair_report.json.
