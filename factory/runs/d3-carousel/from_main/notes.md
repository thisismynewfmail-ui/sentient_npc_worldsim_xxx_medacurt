# d3-carousel notes (the first builder's checklist and findings; not for the repo)

Written on the main machine. machines.json gives this package to helper machine 5: whoever builds it, check what you rely on.
Nothing was ever committed on fp/d3-carousel by me; no suite or gallery has been run.

## Checklist
- [x] read EARLY_START, coordinator notes, plan section, decisions, integration rows, audit F/D findings
- [x] read kindspec.py, devices.py (framework), panel.py (Controls, compile, monitor), panel_math (carousel), social, ambient, klines rules
- [x] read client: kinds_common, biomech, bmat, devices.js (manager, helpers), CLIENT 6.1, handbook 06_look.md, interface.md of the runner
- [x] design.md
- [ ] draft: kspec, dev, klines, tests, kind js, pose js, page
- [ ] stubs landed -> ff merge, lay drafts, commit
- [ ] own checks green, framework suites for the kind
- [ ] gallery sheets read, iterated; review.md
- [ ] live=True; final gate; owncheck; report.md, doc_delta.md, needs.md, builder_report.json

## Facts found in the code (base f43b66c)
Server
- panel_math: load carousel = (lancet/5 + horn + grip + bell)/4, 0 while halted or locked; muted -> bell 0. IN names: lancet horn grip bell
  halted locked muted (FLAGs). proj_carousel -> conf {lancet, horn, grip, bell}.
- EXPOSURE names usable: lancet, grip, spo2, fear, ache, (held_s, held_after by the framework). No "horn" -> the horn is `spo2`.
- ledger: hive["ledger"][nid] = {..., "t": float > 0, "g": {build, stamina, voice, nerve, mind, "c"}}. alloc._know trusts the entry only if
  fresh (3 d; archive 2 d) and g.c * 0.8^min(2, notes.falter) >= 0.5 (one c for the whole entry). A grade or reading that is None reads as the
  population mean, so a reading whose own confidence is < 0.5 is written None; keep per-test confidences beside (cf) for the panel.
- hb, plt, plasma are deficits (1 - x is the donor's worth); titre, marrow, tone, hyg, hush plain.
- cantor.note(hive, nid, "falter", now=now) counts; economy_minds 1295's "re-graded sooner" was DELETED by audit F2: never bring her back sooner.
- cantor._plan_carousel: newcomers, then stale; appointment why "grade"; only women not in a session.
- ECO.put(hive, "towndust", .2, dev); ECO.learn(hive, "reflex"|"anatomy", x) (0..1). The settle does NOT decay study: the kind's work() must
  (reflex 0.1/day, anatomy 0.02/day). Nobody consumes `reflex` yet (economy_minds 228: a Reaper's threshold) -> tell the coordinator.
- hive_band loot = tray "census": dev["tray"]["census"] is the bander's magazine (row tray {"census": 12}); census never rides belts.
- sabotage "jam": st.on False, proc.stopped, dev.jam, st.jam = True; resume() undoes all. "stale:ledger" -> t = 0 for EVERY occupant's entry.
- monitor: a care verb may not raise a st key unless harsh says so ({"mute": "down"}); procedure flags; held_s to exit_t; held_after.
- st.jam lamp: the framework only reads `st.jam is True` -> own state source.
- dev["body"] is filled once at founding (k.body_at with st0) and g.sc is made from it: g.sc = the ring at wheel step 0, for good. A held
  woman's place is k.body_at(dev, slot, n) every tick: return the frame of station (slot + k) % 6 there and she moves with the wheel.
  Framework2 compares g.sc with body_at on a fresh device (k = 0): both hold.
- The generator's ring (hive2/deck1.py hub_and_paddock) is at r 2.6, slot 0 at blueprint EAST, going clockwise from above; the plinth is flush
  hollow_socket cells r <= 3.5; CLIENT 6.1 says r 2.15 and station 0 at the front (-z). g.sc is what is in the world: the model must take its
  ring from it (radius 2.6, disc about 2.95) and never from the formula.
- gates (hub): ward 180 deg, quiet 225, atelier 270, rest 315, works 45, blood 135, r 6.2.
- SpO2 is a body vital the framework guards (only ever its own floor); body.py eases it toward 98 at 0.15/s.
Client
- helpers in devices.js: _mesh _inst _flex _ribbons _points _span _spanM _ik _toWorld _toLocal _model _cuffPoints _raise _face _static _nearGroup
  _farGeo _memb; frame() runs every frame near, every third far; broken freezes it; `ownGlow`/dev.kog for the kind's own base glow.
- skinned meshes: bmat 'bone+SKIN' is a listed program form, 24 pieces a mesh (aK).
- pose module: `export {} from './pose_carousel.js';` in poses_all.js (a bare import breaks test_hollow_people's copier) - the stub's job, check it.
- hx values reach her pose one frame late; `s` is null for stand-ins; sg = 0 and sp = NaN for them.
- service rows need a point on the machine >= .5 m from her face, never at chest, belly or hips; without a table the worker goes to the middle.
Handbook 6.6 for this kind: a black disc 5 m wide, one mast, six folded forelegs over it; dead still, then a 60 degree ratchet swing, a hard
stop; a green seam under the rim; not a roundabout (no poles, no canopy).
