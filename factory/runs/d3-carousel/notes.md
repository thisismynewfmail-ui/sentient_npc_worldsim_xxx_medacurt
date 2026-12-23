# d3-carousel notes (my own checklist; not for the repo)

## Checklist
- [x] read EARLY_START, coordinator notes, plan section, decisions, integration rows, audit F/D findings
- [x] read kindspec.py, devices.py (framework), panel.py (Controls, compile, monitor), panel_math (carousel)
- [x] read captive_mind/klines loader, social, ambient, chores (wp23), client (devices.js, biomech.js, bmat.js, kinds_*), galleries
- [x] design.md
- [x] draft: kspec, dev, klines, tests, kind js, pose js, page
- [x] stubs landed -> ff merge, lay drafts, commit
- [x] own checks green, framework suites --kind
- [x] gallery sheets read, iterated; review.md
- [x] live=True; final gate; owncheck; report.md, doc_delta.md, needs.md, builder_report.json

## Facts found in the code (base f43b66c)
- panel_math: load carousel = (lancet/5 + horn + grip + bell)/4, 0 while halted or locked; muted -> bell 0. IN names: lancet horn grip bell
  halted locked muted (FLAGs). proj_carousel -> conf {lancet, horn, grip, bell}.
- EXPOSURE names usable: lancet, grip, spo2, fear, ache, (held_s, held_after by the framework). No "horn" -> the horn is `spo2`.
- ledger: hive["ledger"][nid] = {..., "t": float > 0, "g": {build, stamina, voice, nerve, mind, "c"}}. alloc._know trusts the entry only if
  fresh (3 d; archive 2 d) and g.c * 0.8^min(2, notes.falter) >= 0.5. A grade or reading that is None reads as the population mean, so a
  reading with its own confidence < 0.5 is written None (kept in `raw`/`cf` for nobody) - per-test confidence in `cf`.
- DEFICITS hb, plt, plasma are deficits (1 - x is the donor's worth); titre, marrow, tone, hyg, hush plain.
- cantor.note(hive, nid, "falter", now=now) counts; "re-graded sooner" was DELETED (audit F2): never bring her back sooner.
- cantor._plan_carousel: newcomers (st new / no ledger dict) then stale; appointment why "grade"; only women not in a session.
- economy: ECO.put(hive, "towndust", .2, dev); ECO.learn(hive, "reflex"/"anatomy", x) (0..1). The settle does NOT decay study: the kind's work()
  must (reflex 0.1/day, anatomy 0.02/day). Nobody consumes `reflex` yet (Reapers: castes, wp23?) -> tell the coordinator.
- hive_band loot = tray "census": dev["tray"]["census"] is the bander's magazine (row tray {"census": 12}); census never rides belts
  (RIDES = STOCKS only). TRAY_ITEM census -> hive_band.
- sabotage "jam": st.on False, proc.stopped, dev.jam, st.jam = True (if the row's st names jam). resume(): undoes all. stale:ledger -> every
  occupant's entry t = 0.
- monitor: a care verb may not raise a st key unless harsh says {"mute": "down"} (check); procedure flags started; held_s to exit_t; held_after.
- st.jam lamp: framework only reads `st.jam is True` -> own state source.
