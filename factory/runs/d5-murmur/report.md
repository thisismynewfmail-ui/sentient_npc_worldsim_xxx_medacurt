# WP-D5.3 murmur: report

Branch fp/d5-murmur, live=True. Logs: runs/d5-murmur/logs. Pictures: out/d5-murmur/final, final_people, tabs.

## Green
- test_hollow_kind.py --kind murmur (from fp/wp31r 7f61f73, in an export of this branch): 89 ok, 3 failed, 2 skipped. All three failures are one false alarm of U5 (needs 5): field names hollow_cm and hollow_where read as effects.
- test_hollow_panel --kind, lines, words, economy, shaders, devices, biomech, decks, holds, standins, saves, site2, panel_client, econz, body_devices, work_devices, tools: rc 0.
- test_hollow_castes2 --kind murmur --unit (branch fp/wp23 merged into an export): 26 checks, 0 failed.
- hollow_devices_gallery --sheets all and hollow_people_gallery: rc 0, no gate failed, pictures read.
- Client gate on the draft: 9 draws, under 14000 triangles; heap 224 B a frame, the same as without the kind (it was 272 before the fix).

## Red because the kind is live (needs 6; the tests assume otherwise, none fixed here)
minds2 (1), cantor2 F2 (1), captive_mind modes (1: hoarse), factory_client N-5b (1), chores section K (2), registry (3 more than base), growth U6 (1), creative I-ALARM (1).

## Red on factory-next too, same names
registry (10), background (7), controls_fuzz S4 (1: economy._fail is missing), people (2), factory_client pose of arbour (1), framework2 (1), safety (3), logistics (5), growth (8).
controls_fuzz: S4 stops part way on both trees, so I-CARE was not completed there; the other sections pass for murmur.

## Not run
- test_hollow_kind.py --world: the option is not in the runner yet. No session of the real game has been played with this kind.
- test_hollow_floor2.py and test_hollow_balance.py: on no branch yet. U3 (weakest woman, two game days) stands in for the floor.
- G4's rule for a pregnant woman: hollow.takeable is not in factory-next.

Creative, this branch, five runs: I-ALARM red in all; "back in survival" also red in two and "a Sentinel runs" in one of the three light-lane runs; neither in the two timed runs. Four base runs were clean. I read
the two extra reds as load, but the base was never run at the same moment.

## Deviations
See design.md. Shared-code asks: needs.md.
