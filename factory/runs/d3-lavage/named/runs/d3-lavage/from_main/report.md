> FROM YOUR COORDINATOR, 12:15: your KindSpec row lacks verbs/effects: end of runs/d3-lavage/coordinator_notes.md.

> FROM YOUR COORDINATOR, 12:05: another binding section at the end of runs/d3-lavage/coordinator_notes.md (merge ecde7dd; blocks are no longer drawn).

> FROM YOUR COORDINATOR, 11:45: new binding section at the end of runs/d3-lavage/coordinator_notes.md: read it before you go on.

# WP-D3.5 lavage (after the repair)

All 23 findings of the two verdicts were confirmed. 22 are fixed in this package's files, one of them (women scraping the arches) only as far as the hall's 1.0 m pillar gap allows; the 23rd (panel load HEAVY/BAD) lies in panel_math and is handed over. factory-next is merged twice and the per-kind runner is green on the final code. Five suites are red on this branch and green on factory-next, or redder than there: minds2, chores, registry, factory_client, shaders; controls_fuzz has 2 reds more. I read these as assumptions in shared suites and tools, listed in needs.md.

## Acceptance
- **test_hollow_kind.py --kind lavage (runner in factory-next, from the branch)**: PASS on 5 seeds of the final code (1796125760, 21-24): 144 ok, 0 failed, 2 skipped: U-C (WP-23 absent) and G4 (a pregnant woman refused: hollow.takeable absent). Neither is proven. --world is NOT RUN: this runner lists it in its help but its parser refuses it
- **check_mind.py --kind lavage**: PASS, 0 failures, 0 notes
- **devkit client gate**: PASS: 12 draws / 29,840 triangles near (13 / 29,908 jammed), 4 draws far
- **devkit panel gate**: PASS on the timed lane; one timing red under load before (0.36 ms against 0.3)
- **devkit pose gate**: PASS, 0 failures; run before the last commits, pose file unchanged since that run
- **words, lines, holds, standins, captive_mind --no-world, devices, econz, panel_client, panel, saves**: PASS
- **castes2, floor2 --kind lavage**: PASS, on scratch merges with fp/wp23 and fp/wp28: neither suite is in factory-next
- **test_hollow_controls_fuzz.py --kinds lavage**: RED, 3, all S4: ECO._fail is missing (also red on factory-next, 1) and the twin world holds no lavage, so I-CARE judged 0 verbs: unproven for this kind
- **test_hollow_minds2.py**: RED, 1, green on factory-next: the suite expects no factory kind to be live
- **test_hollow_chores.py**: RED, 1, green on factory-next: its fallback check assumes no kind has service rows
- **test_hollow_registry.py**: RED, 1, green on factory-next: dump_kindspec.py output differs from dump(); cause as the verifier read it (device modules not imported), needs.md 8
- **test_hollow_factory_client.py**: RED, 1, green on factory-next: every holding kind's pose is in HOLD_KINDS and is the server's hold.k (['lavage: lavage']) (needs.md 3)
- **test_hollow_shaders.py**: RED, 1, green on factory-next: drover, consoler and lexicon cover too few pixels. Reading: the 18 m lane stands before them in a scene spaced 4 m; not proved by a changed test
- **test_hollow_framework2.py**: RED, 1, the same on factory-next
- **test_hollow_background.py**: RED, 11-12: the non-timing reds are the same checks as on factory-next; the rest are timings (next line)
- **test_hollow_economy.py, test_hollow_cantor2.py**: RED on timings only (run time over 3 s, a decision over 3.0 ms). Three alternating timed runs against factory-next: both trees go over the limits, neither consistently slower; machine load was about 11, so a small added cost is not excluded
- **check_fit at the lane places**: Waiting and aside places clean on both lanes at 1.50, 1.67 and 1.92 m. At the pillars: 1.50 m clean; 1.67 m broad brushes a sleeve up to 3.0 cm; 1.92 m broad 7-8 cm (see deviations)
- **mutations**: 15 guards broken one at a time in a scratch copy: 14 went red at once; the 15th (the note kept after she leaves) stayed green, so the check was strengthened (1393259e) and now goes red
- **devices gallery, people gallery**: rc 0, no browser errors. Device sheet and the lavage pose rows read; the other kinds' rows and the stand-ins sheet not read this time. In "close look - day" and "working state" a walking woman stands right before the camera and hides part of the view
- **owncheck, signatures**: CLEAN, 7 files; all commits signed; worktree clean

## Commits of the repair
- 4e73316b merge factory-next (a2bab73)
- 700fc985 the floor, the pass and the exit hold in every case
- a52d6db2 a lane she fits through, and a machine whose state shows
- 3553d322 the jam's hinge makes no numbers, and the budget holds jammed
- 4eb1aff9 merge factory-next (46b0af4b)
- 7ac39364 the will flag read where it is named, a chore's own gesture
- 1393259e a check that the hive's note goes when she does
- 0d5a7119 checks that hx's names stay hers and the Looks stay green

## Deviations
Broad women of 1.92 m (shoulders about 1.10 m) still brush 7-8 cm at the pillars: the hall leaves 1.0 m between its own pillars, so the machine cannot give more; 1.67 m broad brushes a sleeve up to 3 cm. st gains o and vw, st.d step 2.0; cap_h 2.0 instead of 0.5 (four on the long lane, on foot or with one digging in). Extra mode count; events still, out, unwashed, phrase. Vent keeps the floor running although its effect is 'stop', and the settle books no torque for it. A pass walked out of the world is owed in proc.owe until the background queue writes it into her record. 13 draws while jammed, near triangles 29.8k of 30k.

## Blocked
Nothing in the seven files. For a fully green tree others must change: the suites that expect no live kinds or service rows, the shaders scene, dump_kindspec.py, the fuzz's S4 (all in needs.md). G4 waits for hollow.takeable; cantor's NOTE_KEYS should take `washed` (without it a note taken while she stands aside drops the key until the lane's next turn); panel_math._l_lavage still calls an ordinary walk HEAVY/BAD.

## Findings
SERVER. 1 staggered joins: real; join times are kept in proc.in and the floor runs to each; 24 random staggered joins, one step against 1 s steps. 2 owed pass lost after 72 gh: real; written by background.io or given to the live body, no time limit; tested at 4 days. 3 'washed' exit far: real; now hive note notes.washed, near and far. 4 vented words: real; body text, events, memory follow what she breathed (`unwashed`). 5 body text on a standing floor: real, fixed. 6 'eight arches' on the short lane: real, worded without a number. 7 vapour warmth dial: real; felt and drawn (st.vw). 8 slow floor ends sessions early: real; session_s from the slowest pace. 9 page promises: real, reworded; the rule itself is needs.md 6. 10 junk proc: real; heals, 15 kinds of junk tested. 11 unseen restart needs a wright: real; any caste of the chore's row.
CLIENT. 1 snap's u/sp overriding the pose: real; snap dropped, a check keeps the names apart. 2 aside inside the last ribs and 3 short lane waiting in ribs: real, moved, check_fit clean. 4 plates and bones in the lane: real, moved out to the pillar faces; remainder under deviations. 5 Looks hue/arch dead: real, live now. 6 first slider turns it orange: real; own default dropped, checked. 7 jam not visible: real; a scale lifts, wave and glow run down with the floor. 8 core ends through the plates: real, seated. 9 flat flank: real, lames and claws. 10 30 m model: real, thicker ribs, webs, throats. 11 vapour hardly visible: real, 14 columns within uI 0.12. 12 HEAVY/BAD: real, but panel_math is not this package's file: needs.md 5.
FOUND BESIDES: the anchor block showed through the floor; women floated 6 cm when waiting or aside; the machine ran on without power; the jam hinge allocated each frame; the will flag was not read where the mind gate looks (R-5).
PROOF: most server fixes and the lane, waiting, aside, Looks and haze fixes have a mutation that turns a check red. No mutation was made for junk entries other than d, the restart by caste, the snap names, the jam scale, or for findings 8-10 of the client, which rest on pictures and the gates.
