# WP-D6.4 mindseye - working notes (builder)

Status log (UTC, Dec 23)
- 09:27 stubs not in factory-next (tip f43b66c). Early start: reading done for kindspec, panel, growth, economy, logistics, captive_mind (to 2110), devices.

## Checklist
- [x] design.md
- [x] drafts of the seven files in draft/
- [x] stubs landed -> git merge --ff-only factory-next -> drafts laid over
- [x] kspec row
- [x] dev_mindseye.py (procedure, bg, panel)
- [x] klines
- [x] tests/kinds/mindseye.py
- [x] kind_mindseye.js
- [x] pose_mindseye.js
- [x] docs page
- [x] pictures read, review.md
- [x] live=True
- [x] gates (plan 2.0, 1-10)
- [x] report.md, doc_delta.md, needs.md, builder_report.json, owncheck

## Facts from the code (base f43b66c)
- progress of a design: eco["study"]["designs_p"] (ECO.learn / ECO.study); st.des = its stepped display.
- a finished design: logistics.put(hive, "designs", n, dev) -> tray (row tray names it) or bank; belts carry it.
- tools: logistics.take(hive, "tools", 1, why, out=list).  Names of routed tools: eco["stats"]["routed"].
- a flaw: eco["growth"]["flaws"].append({"by": nid, "t": now}); growth.upgrade / _queue_step give it to a device U(2,5) days later.
- bottleneck kind: growth.view(hive)["plan"]/["up"], growth._bottleneck_kind(hive).
- rate: ECO.made(H, hive, dev, "designs", h, occ) x eco_units; ECO.rate(hive, dev).
- "slate" is no resource; the tray key is "designs"; LOOT design_slate takes from the bank (stock).
- BASE_CAP designs 3.0 + the row's stores add up: check the stub.
- numeric eats are drawn by the settle by itself: tools "1 a design" must not be a number the settle also draws.
- will flag: kindspec.will(ah, "flaw", 0.05), one call site.
- runner: F/runs/wp31r/interface.md (U1-U9, U-E, U-W, U-C, U-M, G1, G4, G5, OWN).

- 10:25 done: see report.md. Not run: --world, floor2, castes2 (not in the tree).

- repair done (11:40): see report.md 'After the repair'. Findings all confirmed; server and client fixed; suites, galleries, owncheck run.

- repair 2 done (12:25): three findings confirmed and fixed; see report.md 'After repair 2'.
