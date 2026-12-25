# needs: d1-galley

FOR EVERYONE
- `test_hollow_panel.py` now judges every kind with all places filled: at most 0.3 ms of CPU a pass and 1536 bytes for the held tab's message. A kind of eight places fails both if `Kind.vals` reckons
  everything each time. Way out: `dev_galley.Vals` (a dict that works out a group when one of its keys is read), and at most three short fields in the slot map.
- A fluid's `uFlow` is multiplied by the clock in the shader: change it and the whole tube jumps. Add up the way gone yourself and set `uFlow = way / D.U.uTime.value`.
- Import `sentient.hollow.devices` before any `dev_*` module (else a circular import). `mind.readers` must name "Class.method". `withAttr` does not replace an attribute that is there.
- Numbers read from a frozen object inside `pose()` are boxed: copy them to module constants.

0. MOST IMPORTANT, sentient/hollow/economy.py (or whoever owns the sap's consequences): LOW SAP MAKES NO DOOR SLACK. route.py `slack()` and manager.py's warden read `hive["doors"][id]["slack"]`, but only
   growth.py writes it (a dying hive). Reproduce from a tree's root: `python3 -B F/runs/d1-galley/from_main/repro_slack.py`: 600 s at sap 0.0, ten sap doors, `hive["doors"]` stays empty. So the Galley's
   valve empties the line and spreads the rumour, but the doors it promises cannot be forced yet. Proposed: in the economy's beat, sap < 0.25 sets `slack` on every sap door, sap >= 0.25 takes it off (not where `fell`).
1. kits / panel.py, `_v_slotmap` + `_values`: with `vals` replaced by a ready dict, a pass of the Galley's held tab still costs about 0.22 ms (eight contexts, `tollx`, `q`). Limit 0.3. The kind's own part is
   now about 0.14 ms (it was 1.2). Reproduce: `python3 -B tests/test_hollow_panel.py --kind galley`. Proposed: reckon the eight tolls and names once a second, or let the limit grow with the places.
2. wp31s / tests/test_hollow_registry.py, "cantor._rested's limits == rested(med, CROWNED)": CROWNED now holds the Galley with an entry gate of its own (strain < 0.25, energy > 0.7, integration 2.3); the
   v1 equality can only hold for `[k for k in CROWNED if k in V1_KINDS]`.
3. kindspec._event does `from ..life.mind import EMOTIONS` while the rows load, so "kindspec in a clean interpreter loads nothing of the game" fails as soon as ONE live row has a mind event (test_hollow_cantor2.py's purity check too). Proposed: a copy
   of the names in kindspec, held equal by the suite, as MIND_SIGNS is.
4. tests/test_hollow_safety.py: wave 0's tables; compares `dev.st` before and after a panel opens (`panel.ensure_clues` writes `st.clue`); `sec_world` min() of an empty list. Three of the five fail on the base.
5. tests/test_hollow_controls_fuzz.py S4: `economy._fail` does not exist (base too).
6. hive2/deck3.py puts the Galley's stand at (3, 0, 5) of the model, 5 m from the relief valve: the kind has a lever there; a chore at the valve itself would need a second stand.
7. branch `fp/wp28` carries a merge (3fcfc27) of a trunk commit named "The Breeder", which does not agree with decisions.md's content boundaries. It is not in factory-next; I did not touch it.

## Dec 24 (repair)
Closed since: 1 (panel budget by places), 2, 3 (registry is green with the Galley live). STILL OPEN: 0 (low sap makes no door slack: repro_slack.py on factory-next 3076f61c, 0 entries; routed to kits as its item 3).
8. hive2/deck3.py `galley_well` (or panel.py `_near`): THE PANEL DOES NOT OPEN FROM THE MACHINE'S OWN STAND. The anchor is bench 0 at the bow, OPEN_R 7 m; the stand is 8.1 m off, the last bench 8.0 m
   (`python3 -B F/runs/d1-galley/verify/probe4.py` from a tree's root). Proposed, best first: in panel.py measure to the nearest of the anchor, the device's `sc` cells and its `stand` (cures every long
   machine); or `h.consoles.append(...)` on the sternmost keel socket in `galley_well`.
9. standins.js: the crowd figures keep person.js's old measures; since main's web/js/folk the live women have other bodies, so test_hollow_people's "the crowd's figure within 2 cm of the live woman"
   fails for every kind (the Drover's Ring: 366 mm; the Galley: 181 mm). Its fit check (FIT_JS) also still measures the old bodies: it does not load folk/index.
10. tools/hollow_devices_gallery.mjs still builds its small world with H = 128 (line 248): since the world is 192 high no device is found and every sheet fails; it also draws person.js bodies, not web/js/folk
   (cure: H = 192 and `await import("/js/folk/index.js")` after person.js, as hollow_people_gallery.mjs does).
